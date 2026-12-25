import { useState, useEffect } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { api } from '../../lib/api/apiClient'
import { assignmentSchema } from '../assignments/assignments.types'
import type { Session } from '../users/users.types'
import { Workspace } from './Workspace'
import {
  creation,
  errorText,
  headers,
  overdue,
  pages,
  reasonSchema,
  sessionRow,
  type Lesson,
} from './sessions'
import { z } from 'zod'

export function SessionsPage() {
  return (
    <Workspace title="Planificar sesiones" permission="sessions.read">
      {(profile, scope) => <Planner profile={profile} scope={scope} />}
    </Workspace>
  )
}
function Planner({ profile, scope }: { profile: Session; scope: string }) {
  const manage = profile.effective_grants.some((g) => g.permission_code === 'sessions.manage')
  const [now, setNow] = useState(Date.now)
  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), 60000)
    return () => window.clearInterval(timer)
  }, [])
  const [late, setLate] = useState(false)
  const [target, setTarget] = useState<Lesson>()
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm({ resolver: zodResolver(creation) })
  const cancellation = useForm({ resolver: zodResolver(z.object({ reason: reasonSchema })) })
  const client = useQueryClient()
  const key = ['sessions', scope]
  const sessions = useQuery({
    queryKey: key,
    queryFn: ({ signal }) => pages('/class-sessions', sessionRow, signal),
  })
  const courses = useQuery({
    queryKey: ['courses', scope],
    enabled: manage,
    queryFn: ({ signal }) => pages('/assignments', assignmentSchema, signal),
  })
  const action = useMutation({
    mutationFn: async (input: z.infer<typeof creation> | { reason: string; row: Lesson }) => {
      const opts = { headers: headers(profile) }
      return sessionRow.parse(
        'row' in input
          ? await api.patch(
              '/class-sessions/' + input.row.id,
              {
                status: 'cancelled',
                expected_version: input.row.version,
                cancelled_reason: input.reason,
              },
              opts,
            )
          : await api.post('/class-sessions', input, opts),
      )
    },
    onSuccess: async () => {
      setTarget(undefined)
      await client.invalidateQueries({ queryKey: key })
    },
  })
  const visible = sessions.data?.filter((s) => !late || overdue(s, now))
  return (
    <>
      {manage &&
        (courses.isError ? (
          <p role="alert">{errorText(courses.error)}</p>
        ) : (
          <form onSubmit={(e) => void handleSubmit((v) => action.mutate(v))(e)}>
            <fieldset
              disabled={action.isPending || !!target}
              className="flex min-w-0 flex-wrap items-end gap-4"
            >
              <label className="min-w-0 max-w-full">
                Asignación
                <select className="min-w-0 w-full" required {...register('assignment_id')}>
                  <option value="">
                    {courses.isPending ? 'Cargando…' : 'Selecciona una asignación'}
                  </option>
                  {courses.data
                    ?.filter((a) => a.status === 'active')
                    .map((a) => (
                      <option key={a.id} value={a.id}>
                        Grupo {a.group_id.slice(0, 8)} · Materia {a.subject_id.slice(0, 8)} ·{' '}
                        {a.id.slice(0, 8)}
                      </option>
                    ))}
                </select>
              </label>
              <label>
                Fecha
                <input type="date" required {...register('session_date')} />
              </label>
              <label>
                Bloque
                <input
                  type="number"
                  required
                  min={1}
                  max={32767}
                  {...register('block', { valueAsNumber: true })}
                />
              </label>
              <button disabled={!courses.data?.length}>Crear sesión</button>
            </fieldset>
            {!!Object.keys(errors).length && (
              <p role="alert">Revisa la asignación, fecha y bloque.</p>
            )}
          </form>
        ))}
      {target && manage && (
        <form
          onSubmit={(e) =>
            void cancellation.handleSubmit((v) => action.mutate({ ...v, row: target }))(e)
          }
        >
          <label>
            Motivo de cancelación · {target.session_date} · bloque {target.block}
            <input required maxLength={500} {...cancellation.register('reason')} />
          </label>
          {cancellation.formState.errors.reason && <p role="alert">Escribe un motivo.</p>}
          <button disabled={action.isPending}>Confirmar cancelación</button>{' '}
          <button type="button" disabled={action.isPending} onClick={() => setTarget(undefined)}>
            Volver
          </button>
        </form>
      )}
      {action.isError && <p role="alert">{errorText(action.error)}</p>}
      {action.isSuccess && <p role="status">Sesión actualizada.</p>}
      <button aria-pressed={late} onClick={() => setLate(!late)}>
        {late ? 'Ver todas' : 'Solo vencidas'}
      </button>
      {sessions.isPending ? (
        <p role="status">Cargando sesiones…</p>
      ) : sessions.isError ? (
        <p role="alert">{errorText(sessions.error)}</p>
      ) : !visible?.length ? (
        <p>Sin sesiones para mostrar.</p>
      ) : (
        <ul>
          {visible.map((s) => (
            <li
              key={s.id}
              className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-200 py-4"
            >
              <div>
                <strong>
                  {s.session_date} · Bloque {s.block}
                </strong>{' '}
                · {s.assignment_id.slice(0, 8)}
                <p>
                  {overdue(s, now)
                    ? 'Vencida'
                    : { scheduled: 'Programada', completed: 'Completada', cancelled: 'Cancelada' }[
                        s.status
                      ]}{' '}
                  {s.cancelled_reason}
                </p>
              </div>
              {manage && s.status === 'scheduled' && !s.confirmed_at && (
                <button
                  disabled={!!target || action.isPending}
                  onClick={() => {
                    action.reset()
                    cancellation.reset()
                    setTarget(s)
                  }}
                >
                  Cancelar sesión
                </button>
              )}
            </li>
          ))}
        </ul>
      )}
    </>
  )
}
