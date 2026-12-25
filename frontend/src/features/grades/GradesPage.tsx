import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { z } from 'zod'
import { api } from '../../lib/api/apiClient'
import { Workspace } from '../sessions/Workspace'
import { headers, pages, errorText } from '../sessions/sessions'
import type { Session } from '../users/users.types'
import { scheme, type Scheme, loadGrades, changes, keyOf, valueSchema } from './grades'

export function GradesPage() {
  return (
    <Workspace permission="grades.read" title="Registrar notas">
      {(profile, scope) => <Picker profile={profile} scope={scope} />}
    </Workspace>
  )
}
function Picker({ profile, scope }: { profile: Session; scope: string }) {
  const [selected, setSelected] = useState('')
  const schemes = useQuery({
    queryKey: ['schemes', scope],
    queryFn: ({ signal }) => pages('/grading-schemes', scheme, signal),
  })
  const current = schemes.data?.find((s) => s.id === selected)
  if (schemes.isError) return <p role="alert">{errorText(schemes.error)}</p>
  if (!schemes.data) return <p role="status">Cargando esquemas…</p>
  if (!schemes.data.length) return <p>Sin esquemas disponibles.</p>
  return (
    <>
      {!current ? (
        <label>
          Asignación y periodo
          <select value={selected} onChange={(e) => setSelected(e.target.value)}>
            <option value="">Elegir esquema</option>
            {schemes.data.map((s) => (
              <option key={s.id} value={s.id}>
                {s.assignment_id.slice(0, 8)} · {s.period_id.slice(0, 8)}
              </option>
            ))}
          </select>
        </label>
      ) : (
        <Sheet s={current} profile={profile} scope={scope} back={() => setSelected('')} />
      )}
    </>
  )
}
function Sheet({
  s,
  profile,
  scope,
  back,
}: {
  s: Scheme
  profile: Session
  scope: string
  back: () => void
}) {
  const client = useQueryClient()
  const key = ['grades', scope, s.id]
  const data = useQuery({
    queryKey: key,
    queryFn: ({ signal }) => loadGrades(s, signal),
    gcTime: 0,
    refetchOnWindowFocus: false,
    refetchOnReconnect: false,
  })
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isDirty },
  } = useForm({ resolver: zodResolver(z.record(z.string(), valueSchema(s.scale))) })
  const save = useMutation({
    mutationFn: async (values: Record<string, string>) => {
      if (!data.data?.open) throw new Error()
      const records = changes(values, data.data.cells)
      if (!records.length || records.length > 500) throw new RangeError()
      const result = z
        .object({
          affected_count: z.int().nonnegative(),
          scheme_id: z.literal(s.id),
          version: z.int().positive(),
        })
        .parse(
          await api.put(
            '/grading-schemes/' + s.id + '/grades',
            { expected_version: data.data.version, records },
            { headers: headers(profile) },
          ),
        )
      return result.affected_count
    },
    onSuccess: async (_count, values) => {
      reset(values)
      await client.invalidateQueries({ queryKey: key })
    },
  })
  const canWrite =
    data.data?.open && profile.effective_grants.some((g) => g.permission_code === 'grades.write')
  return (
    <>
      <button
        disabled={save.isPending}
        onClick={() => {
          if (!isDirty || window.confirm('¿Descartar cambios sin guardar?')) back()
        }}
      >
        Cambiar esquema
      </button>
      {data.isError ? (
        <p role="alert">{errorText(data.error)}</p>
      ) : !data.data ? (
        <p role="status">Cargando notas…</p>
      ) : !data.data.students.length ? (
        <p>Sin matrículas.</p>
      ) : (
        <>
          <p>
            Escala de {s.scale.min_value} a {s.scale.max_value}. Una casilla vacía significa sin
            nota. {canWrite ? '' : 'Solo lectura.'}
          </p>
          {save.isError && (
            <p role="alert">
              {save.error instanceof RangeError
                ? 'Modifica entre 1 y 500 notas.'
                : errorText(save.error)}
            </p>
          )}
          {save.isSuccess && !isDirty && <p role="status">Notas guardadas: {save.data}</p>}
          <form onSubmit={(e) => void handleSubmit((v) => save.mutate(v))(e)}>
            <div className="overflow-x-auto">
              <table key={data.data.version} className="w-full text-left">
                <thead>
                  <tr>
                    <th>Matrícula</th>
                    {s.components.map((c) => (
                      <th key={c.id}>
                        {c.name}
                        {c.required ? ' *' : ''}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data.data.students.map((student) => (
                    <tr key={student}>
                      <th scope="row">{student.slice(0, 8)}</th>
                      {s.components.map((c) => {
                        const k = keyOf({ enrollment_id: student, component_id: c.id })
                        const g = data.data?.cells.get(k)
                        return (
                          <td key={k}>
                            {g ? (
                              <input
                                className="w-28"
                                aria-label={student + ' ' + c.name}
                                aria-invalid={!!errors[k]}
                                placeholder={c.required ? 'Faltante' : 'Sin nota'}
                                readOnly={!canWrite || save.isPending}
                                defaultValue={g.value ?? ''}
                                {...register(k)}
                              />
                            ) : (
                              'N/D'
                            )}
                          </td>
                        )
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {!!Object.keys(errors).length && (
              <p role="alert">Revisa la escala y usa hasta dos decimales con punto.</p>
            )}
            {canWrite && <button disabled={save.isPending || !isDirty}>Guardar notas</button>}
          </form>
        </>
      )}
    </>
  )
}
