import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Workspace } from '../sessions/Workspace'
import { pages, reasonSchema, errorText } from '../sessions/sessions'
import type { Session } from '../users/users.types'
import { period, transition, conflict, type Period } from './periods'

export function PeriodsPage() {
  return (
    <Workspace title="Cierre de periodos" permission="catalog.read">
      {(profile, scope) => <Periods {...{ profile, scope }} />}
    </Workspace>
  )
}
function Periods({ profile, scope }: { profile: Session; scope: string }) {
  const client = useQueryClient()
  const [notice, setNotice] = useState('')
  const list = useQuery({
    queryKey: ['periods', scope],
    queryFn: ({ signal }) => pages('/periods', period, signal),
  })
  async function refresh(text: string) {
    setNotice(text)
    await client.invalidateQueries({ queryKey: ['periods', scope] })
    await client.invalidateQueries({ queryKey: ['grades', scope] })
  }
  if (list.isPending) return <p role="status">Cargando periodos…</p>
  if (list.isError)
    return (
      <p role="alert">
        {errorText(list.error)} <button onClick={() => void list.refetch()}>Actualizar</button>
      </p>
    )
  return (
    <>
      {notice && <p role="status">{notice}</p>}
      {!list.data.length && <p>Sin periodos disponibles.</p>}
      {list.data.map((row) => (
        <article key={row.id + String(row.version)} className="border-b border-slate-200 pb-5">
          <h2 className="text-lg font-bold">
            {row.name} ·{' '}
            {
              { open: 'Abierto', closed: 'Cerrado', planned: 'Planificado', inactive: 'Inactivo' }[
                row.status
              ]
            }
          </h2>
          <p className="mb-3">
            {row.start_date} — {row.end_date}
          </p>
          {['closed', 'open'].includes(row.status) &&
            profile.effective_grants.some(
              (g) =>
                g.permission_code === (row.status === 'open' ? 'period.close' : 'period.reopen'),
            ) && <Action {...{ row, profile, refresh }} />}
        </article>
      ))}
    </>
  )
}
function Action({
  row,
  profile,
  refresh,
}: {
  row: Period
  profile: Session
  refresh: (text: string) => Promise<void>
}) {
  const reopen = row.status === 'closed'
  const [send] = useState(() => transition(row, profile))
  const action = useMutation({ mutationFn: send, onSuccess: refresh })
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(z.object({ reason: reopen ? reasonSchema : reasonSchema.optional() })),
  })
  const label = reopen ? 'Reabrir periodo' : 'Cerrar periodo'
  return (
    <form
      onSubmit={(e) =>
        void handleSubmit((data) => {
          if (window.confirm(label + ' · ' + row.name + '?')) action.mutate(data.reason)
        })(e)
      }
    >
      {reopen && (
        <label>
          Motivo de reapertura
          <input {...register('reason')} required maxLength={500} disabled={action.isPending} />
        </label>
      )}
      {errors.reason && <p role="alert">Ingresa el motivo de reapertura.</p>}
      <button className="mt-2" disabled={action.isPending || action.isSuccess}>
        {label}
      </button>
      {action.isError && (
        <p role="alert">
          {conflict(action.error)}{' '}
          <button type="button" onClick={() => void refresh('')}>
            Actualizar
          </button>
        </p>
      )}
    </form>
  )
}
