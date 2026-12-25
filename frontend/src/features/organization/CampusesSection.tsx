import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { isApiError } from '../../lib/api/apiClient'
import { CampusDialog } from './CampusDialog'
import { ConfirmDialog } from './ConfirmDialog'
import { organizationActions, organizationErrorText, organizationKeys } from './organization.api'
import type { Campus } from './organization.types'

type Props = {
  userId: string
  institutionId: string
  token: string
  canManage: boolean
  campuses: Campus[] | undefined
  loading: boolean
  error: unknown
  retry: () => void
  selectedCampusId: string
  onSelectCampus: (id: string) => void
  notify: (message: string) => void
  onExpired: () => void
}

export function CampusesSection({
  userId,
  institutionId,
  token,
  canManage,
  campuses,
  loading,
  error,
  retry,
  selectedCampusId,
  onSelectCampus,
  notify,
  onExpired,
}: Props) {
  const client = useQueryClient()
  const keys = organizationKeys(userId, institutionId)
  const [dialogCampus, setDialogCampus] = useState<Campus | null | undefined>()
  const [deactivating, setDeactivating] = useState<Campus | null>(null)
  const [confirmError, setConfirmError] = useState('')
  const [actionError, setActionError] = useState('')
  const mutation = useMutation({
    mutationFn: (input: { id: string; status: 'active' | 'inactive' }) =>
      organizationActions(token).setCampusStatus(input.id, input.status),
  })

  async function changeStatus(campus: Campus, status: 'active' | 'inactive', inDialog: boolean) {
    setActionError('')
    setConfirmError('')
    try {
      await mutation.mutateAsync({ id: campus.id, status })
      await client.invalidateQueries({ queryKey: keys.campuses })
      notify(status === 'active' ? 'Sede reactivada.' : 'Sede desactivada.')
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
        void client.invalidateQueries({ queryKey: keys.campuses })
      }
      const message = organizationErrorText(caught)
      if (inDialog) setConfirmError(message)
      else setActionError(message)
    }
  }

  const items = campuses ?? []
  return (
    <section className="org-section" aria-labelledby="campuses-title">
      <div className="org-section-heading">
        <div>
          <h2 id="campuses-title">Sedes</h2>
          <p>Registra las sedes físicas de la institución y su estado operativo.</p>
        </div>
        {canManage && !loading && !error && (
          <button type="button" onClick={() => setDialogCampus(null)}>
            Agregar sede <span aria-hidden="true">＋</span>
          </button>
        )}
      </div>

      {loading ? (
        <p role="status">Cargando sedes…</p>
      ) : error ? (
        <div className="org-inline-error" role="alert">
          <p>{organizationErrorText(error)}</p>
          <button type="button" className="outline-action" onClick={retry}>
            Reintentar
          </button>
        </div>
      ) : !items.length ? (
        <div className="org-empty">
          <h3>Todavía no hay sedes</h3>
          <p>Registra la primera sede para organizar jornadas y grupos.</p>
        </div>
      ) : (
        <ul className="org-list" aria-label="Sedes de la institución">
          {items.map((campus) => (
            <li key={campus.id} className="org-row">
              <div className="org-row-main">
                <strong>{campus.name}</strong>
                <span>{campus.address ?? 'Sin dirección registrada'}</span>
              </div>
              <span className={'org-badge ' + campus.status}>
                {campus.status === 'active' ? 'Activa' : 'Inactiva'}
              </span>
              <div className="org-row-actions">
                <button
                  type="button"
                  className="outline-action org-small"
                  aria-pressed={campus.id === selectedCampusId}
                  onClick={() => onSelectCampus(campus.id)}
                >
                  Jornadas
                </button>
                {canManage && (
                  <button
                    type="button"
                    className="outline-action org-small"
                    onClick={() => {
                      setActionError('')
                      setDialogCampus(campus)
                    }}
                  >
                    Editar
                  </button>
                )}
                {canManage &&
                  (campus.status === 'active' ? (
                    <button
                      type="button"
                      className="outline-action danger org-small"
                      disabled={mutation.isPending}
                      onClick={() => {
                        setActionError('')
                        setConfirmError('')
                        setDeactivating(campus)
                      }}
                    >
                      Desactivar
                    </button>
                  ) : (
                    <button
                      type="button"
                      className="outline-action org-small"
                      disabled={mutation.isPending}
                      onClick={() => void changeStatus(campus, 'active', false)}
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

      {dialogCampus !== undefined && (
        <CampusDialog
          key={dialogCampus?.id ?? 'new'}
          campus={dialogCampus}
          userId={userId}
          institutionId={institutionId}
          token={token}
          close={() => setDialogCampus(undefined)}
          saved={(message) => {
            setActionError('')
            notify(message)
          }}
          onExpired={onExpired}
        />
      )}

      {deactivating && (
        <ConfirmDialog
          title="Desactivar sede"
          description={`${deactivating.name} dejará de estar disponible para nuevas jornadas y asignaciones. Las jornadas existentes se conservan y puedes reactivarla cuando quieras.`}
          confirmLabel="Desactivar sede"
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
