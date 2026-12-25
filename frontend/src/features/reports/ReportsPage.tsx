import { useEffect, useState, useRef } from 'react'
import { useQuery, useQueries, useMutation } from '@tanstack/react-query'
import { z } from 'zod'
import { api } from '../../lib/api/apiClient'
import { errorText, pages } from '../sessions/sessions'
import { Workspace } from '../sessions/Workspace'
import { filters, report, download, dimensions } from './reports'

export function ReportsPage() {
  return (
    <Workspace title="Informes académicos" permission="reports.read">
      {(profile, scope) => (
        <Reports scope={scope} grants={profile.effective_grants.map((g) => g.permission_code)} />
      )}
    </Workspace>
  )
}
function Reports({ scope, grants }: { scope: string; grants: string[] }) {
  const [offset, setOffset] = useState(0)
  const [values, setValues] = useState<Record<string, string>>({})
  const params = filters(values)
  const options = useQueries({
    queries: dimensions.map(([, , resource]) => ({
      queryKey: ['report-options', scope, resource],
      enabled: grants.includes(resource === 'assignments' ? 'assignments.read' : 'catalog.read'),
      queryFn: ({ signal }: { signal: AbortSignal }) =>
        pages(
          '/' + resource,
          z.object({
            id: z.uuid(),
            name: z.string().optional(),
            campus_id: z.uuid().optional(),
            group_id: z.uuid().optional(),
            shift_id: z.uuid().optional(),
          }),
          signal,
        ),
    })),
  })
  const list = useQuery({
    queryKey: ['reports', scope, params, offset],
    queryFn: async ({ signal }) =>
      report.parse(
        await api.get('/reports/academic', { signal, params: { ...params, limit: 50, offset } }),
      ),
  })
  const controller = useRef<AbortController | null>(null)
  useEffect(() => () => controller.current?.abort(), [])
  const csv = useMutation({
    mutationFn: () => {
      controller.current = new AbortController()
      return download(
        '/reports/academic/export?' + new URLSearchParams(params).toString(),
        'text/csv',
        'informe-academico.csv',
        controller.current.signal,
      )
    },
  })
  const data = list.data
  return (
    <>
      <fieldset disabled={csv.isPending} className="grid gap-3 sm:grid-cols-3">
        <legend className="mb-3 font-bold">Filtros</legend>
        {dimensions.map(([key, title], i) => {
          const option = options[i]
          if (!option.isEnabled) return null
          return (
            <label key={key}>
              {title}
              <select
                disabled={!option.data}
                value={values[key] ?? ''}
                onChange={(e) => {
                  const next = { ...values, [key]: e.target.value }
                  for (const [dependent] of dimensions.slice(i + 1))
                    if (i > 0) delete next[dependent]
                  setValues(next)
                  setOffset(0)
                  csv.reset()
                }}
              >
                <option value="">{option.isPending ? 'Cargando…' : 'Todos'}</option>
                {option.data
                  ?.filter(
                    (o) =>
                      (!o.campus_id || !params.campus_id || o.campus_id === params.campus_id) &&
                      (!o.group_id || !params.group_id || o.group_id === params.group_id) &&
                      (!o.shift_id || !params.shift_id || o.shift_id === params.shift_id),
                  )
                  .map((o) => (
                    <option key={o.id} value={o.id}>
                      {o.name ?? o.id.slice(0, 8)}
                    </option>
                  ))}
              </select>
              {option.isError && <span role="alert">{errorText(option.error)}</span>}
            </label>
          )
        })}
      </fieldset>
      {list.isError ? (
        <p role="alert">{errorText(list.error)}</p>
      ) : !data ? (
        <p role="status">Preparando vista previa…</p>
      ) : (
        <>
          <p role="status">{data.total} registros</p>
          {!!data.items.length && (
            <div className="overflow-x-auto">
              <table className="w-full text-left">
                <caption>Vista previa del informe académico</caption>
                <thead>
                  <tr>
                    {[
                      'Matrícula',
                      'Asignación',
                      'Periodo',
                      'Nota',
                      'Presentes o tarde',
                      'Confirmadas',
                      'Notas pendientes',
                    ].map((label) => (
                      <th key={label}>{label}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data.items.map((r) => (
                    <tr key={r.enrollment_id + r.assignment_id + r.period_id}>
                      <th>{r.enrollment_id.slice(0, 8)}</th>
                      <td>{r.assignment_id.slice(0, 8)}</td>
                      <td>{r.period_id.slice(0, 8)}</td>
                      <td>{r.final_grade ?? 'Sin nota'}</td>
                      <td>{r.attendance_present_or_late}</td>
                      <td>{r.attendance_confirmed}</td>
                      <td>{r.pending_required_grades}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          <div className="flex flex-wrap gap-2">
            <button disabled={!offset} onClick={() => setOffset(Math.max(0, offset - 50))}>
              Anterior
            </button>
            <button disabled={offset + 50 >= data.total} onClick={() => setOffset(offset + 50)}>
              Siguiente
            </button>
            {grants.includes('reports.export') && (
              <button disabled={!data.items.length || csv.isPending} onClick={() => csv.mutate()}>
                {csv.isPending ? 'Descargando…' : 'Descargar CSV'}
              </button>
            )}
          </div>
        </>
      )}
      {csv.isError && <p role="alert">{errorText(csv.error)}</p>}
      {csv.isSuccess && <p role="status">Descarga iniciada.</p>}
    </>
  )
}
