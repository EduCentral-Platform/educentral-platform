import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { isApiError } from '../../lib/api/apiClient'
import { ConfirmDialog } from './ConfirmDialog'
import { Expired } from './Expired'
import { ShiftDialog } from './ShiftDialog'
import {
  listShifts,
  organizationActions,
  organizationErrorText,
  organizationKeys,
  requiresLogin,
} from './organization.api'
import { shiftRange, type Campus, type Shift } from './organization.types'

type Props = {
  userId: string
  institutionId: string
  token: string
  canManage: boolean
  campuses: Campus[]
  campus: Campus
  onSelectCampus: (id: string) => void
  notify: (message: string) => void
  onExpired: () => void
}

export function ShiftsSection({
  userId,
  institutionId,
  token,
  canManage,
  campuses,
  campus,
  onSelectCampus,
  notify,
  onExpired,
}: Props) {
  const client = useQueryClient()
  const keys = organizationKeys(userId, institutionId)
  const [dialogShift, setDialogShift] = useState<Shift | null | undefined>()
  const [deactivating, setDeactivating] = useState<Shift | null>(null)
  const [confirmError, setConfirmError] = useState('')
  const [actionError, setActionError] = useState('')
  const query = useQuery({
    queryKey: keys.shifts(campus.id),
    queryFn: ({ signal }) => listShifts(campus.id, signal),
    retry: false,
    gcTime: 0,
  })
  const mutation = useMutation({
    mutationFn: (input: { id: string; status: 'active' | 'inactive' }) =>
      organizationActions(token).setShiftStatus(input.id, input.status),
  })
  const campusActive = campus.status === 'active'

  async function changeStatus(shift: Shift, status: 'active' | 'inactive', inDialog: boolean) {
    setActionError('')
    setConfirmError('')
    try {
      await mutation.mutateAsync({ id: shift.id, status })
      await client.invalidateQueries({ queryKey: keys.shifts(campus.id) })
      notify(status === 'active' ? 'Jornada reactivada.' : 'Jornada desactivada.')
      setDeactivating(null)
    } catch (caught) {
      if (isApiError(caught) && caught.status === 401) {
        onExpired()
        return
      }
      if (isApiError(caught) && caught.status === 403) {
        void client.invalidateQueries({ queryKey: ['users-session'] })
      }
      if (isApiError(caught) && caught.status === 404) {
        void client.invalidateQueries({ queryKey: keys.shifts(campus.id) })
      }
      const message = organizationErrorText(caught)
      if (inDialog) setConfirmError(message)
      else setActionError(message)
    }
  }

  if (requiresLogin(query.error)) return <Expired />
  const shifts = query.data?.items ?? []
  return (
    <section className="org-section" aria-labelledby="shifts-title">
      <div className="org-section-heading">
        <div>
          <h2 id="shifts-title">Jornadas</h2>
          <p>Define los horarios de jornada escolar por sede, en hora local.</p>
        </div>
        {canManage && campusActive && (
          <button type="button" onClick={() => setDialogShift(null)}>
            Agregar jornada <span aria-hidden="true">＋</span>
          </button>
        )}
      </div>

      <div className="org-field org-campus-picker">
        <label htmlFor="shift-campus">Sede para jornadas</label>
        <select
          id="shift-campus"
          value={campus.id}
          onChange={(event) => onSelectCampus(event.target.value)}
        >
          {campuses.map((item) => (
            <option key={item.id} value={item.id}>
              {item.name}
              {item.status === 'active' ? '' : ' (inactiva)'}
            </option>
          ))}
        </select>
      </div>

      {!campusActive && (
        <p className="org-note">
          La sede está inactiva. Reactívala para crear nuevas jornadas; las existentes se conservan.
        </p>
      )}

      {query.isPending ? (
        <p role="status">Cargando jornadas…</p>
      ) : query.isError ? (
        <div className="org-inline-error" role="alert">
          <p>{organizationErrorText(query.error)}</p>
          <button type="button" className="outline-action" onClick={() => void query.refetch()}>
            Reintentar
          </button>
        </div>
      ) : !shifts.length ? (
        <div className="org-empty">
          <h3>Esta sede aún no tiene jornadas</h3>
          <p>
            {campusActive
              ? 'Agrega una jornada con hora de inicio y hora de fin.'
              : 'Cuando reactives la sede podrás agregar jornadas.'}
          </p>
        </div>
      ) : (
        <ul className="org-list" aria-label={`Jornadas de ${campus.name}`}>
          {shifts.map((shift) => (
            <li key={shift.id} className="org-row">
              <div className="org-row-main">
                <strong>{shift.name}</strong>
                <span className="org-shift-range">{shiftRange(shift)}</span>
              </div>
              <span className={'org-badge ' + shift.status}>
                {shift.status === 'active' ? 'Activa' : 'Inactiva'}
              </span>
              <div className="org-row-actions">
                {canManage && (
                  <button
                    type="button"
                    className="outline-action org-small"
                    onClick={() => {
                      setActionError('')
                      setDialogShift(shift)
                    }}
                  >
                    Editar
                  </button>
                )}
                {canManage &&
                  (shift.status === 'active' ? (
                    <button
                      type="button"
                      className="outline-action danger org-small"
                      disabled={mutation.isPending}
                      onClick={() => {
                        setActionError('')
                        setConfirmError('')
                        setDeactivating(shift)
                      }}
                    >
                      Desactivar
                    </button>
                  ) : (
                    <button
                      type="button"
                      className="outline-action org-small"
                      disabled={mutation.isPending}
                      onClick={() => void changeStatus(shift, 'active', false)}
                    >
                      Reactivar
                    </button>
                  ))}
              </div>
            </li>
          ))}
        </ul>
      )}

      {actionError && (
        <p className="org-form-error" role="alert">
          {actionError}
        </p>
      )}

      {dialogShift !== undefined && (
        <ShiftDialog
          key={dialogShift?.id ?? 'new'}
          shift={dialogShift}
          campusId={campus.id}
          campusName={campus.name}
          userId={userId}
          institutionId={institutionId}
          token={token}
          close={() => setDialogShift(undefined)}
          saved={(message) => {
            setActionError('')
            notify(message)
          }}
          onExpired={onExpired}
        />
      )}

      {deactivating && (
        <ConfirmDialog
          title="Desactivar jornada"
          description={`${deactivating.name} dejará de ofrecerse para nuevas asignaciones y programaciones. Puedes reactivarla cuando quieras.`}
          confirmLabel="Desactivar jornada"
          busyLabel="Desactivando…"
          busy={mutation.isPending}
          error={confirmError}
          cancel={() => {
            setConfirmError('')
            setDeactivating(null)
          }}
          confirm={() => void changeStatus(deactivating, 'inactive', true)}
        />
      )}
    </section>
  )
}
