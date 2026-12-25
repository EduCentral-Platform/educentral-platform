import { zodResolver } from '@hookform/resolvers/zod'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useId, useRef, useState } from 'react'
import { useForm } from 'react-hook-form'
import { isApiError } from '../../lib/api/apiClient'
import { organizationActions, organizationErrorText, organizationKeys } from './organization.api'
import {
  campusFormSchema,
  campusInput,
  type Campus,
  type CampusFormValues,
} from './organization.types'
import { useModalDialog } from './useModalDialog'

type Props = {
  campus: Campus | null
  userId: string
  institutionId: string
  token: string
  close: () => void
  saved: (message: string) => void
  onExpired: () => void
}

export function CampusDialog({
  campus,
  userId,
  institutionId,
  token,
  close,
  saved,
  onExpired,
}: Props) {
  const client = useQueryClient()
  const keys = organizationKeys(userId, institutionId)
  const dialogRef = useRef<HTMLDialogElement>(null)
  const titleId = useId()
  const [failure, setFailure] = useState('')
  useModalDialog(dialogRef)
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<CampusFormValues>({
    resolver: zodResolver(campusFormSchema),
    defaultValues: {
      name: campus?.name ?? '',
      address: campus?.address ?? '',
    },
  })
  const mutation = useMutation({
    mutationFn: (values: CampusFormValues) => {
      const actions = organizationActions(token)
      const payload = campusInput(values)
      return campus ? actions.updateCampus(campus.id, payload) : actions.createCampus(payload)
    },
  })
  const busy = mutation.isPending || isSubmitting

  async function submit(values: CampusFormValues) {
    setFailure('')
    try {
      await mutation.mutateAsync(values)
      await client.invalidateQueries({ queryKey: keys.campuses })
      saved(campus ? 'Sede actualizada.' : 'Sede creada.')
      close()
    } catch (error) {
      if (isApiError(error) && error.status === 401) {
        onExpired()
        return
      }
      if (isApiError(error) && error.status === 403) {
        void client.invalidateQueries({ queryKey: ['users-session'] })
      }
      if (isApiError(error) && error.status === 404) {
        void client.invalidateQueries({ queryKey: keys.campuses })
      }
      setFailure(organizationErrorText(error))
    }
  }

  return (
    <dialog
      ref={dialogRef}
      className="org-dialog"
      aria-labelledby={titleId}
      onCancel={(event) => {
        event.preventDefault()
        if (!busy) close()
      }}
      onMouseDown={(event) => {
        if (event.target === event.currentTarget && !busy) close()
      }}
    >
      <span className="org-dialog-eyebrow">Sedes</span>
      <h2 id={titleId}>{campus ? 'Editar sede' : 'Agregar sede'}</h2>
      <form
        noValidate
        className="org-dialog-form"
        onSubmit={(event) => void handleSubmit(submit)(event)}
      >
        <div className="org-field">
          <label htmlFor="campus-name">Nombre de la sede</label>
          <input
            id="campus-name"
            {...register('name')}
            required
            maxLength={120}
            autoComplete="off"
            disabled={busy}
            aria-invalid={!!errors.name}
            aria-describedby={errors.name ? 'campus-name-error' : undefined}
          />
          {errors.name && (
            <p id="campus-name-error" className="org-field-error" role="alert">
              {errors.name.message}
            </p>
          )}
        </div>

        <div className="org-field">
          <label htmlFor="campus-address">Dirección (opcional)</label>
          <input
            id="campus-address"
            {...register('address')}
            maxLength={250}
            autoComplete="off"
            disabled={busy}
            aria-invalid={!!errors.address}
            aria-describedby={errors.address ? 'campus-address-error' : undefined}
          />
          {errors.address && (
            <p id="campus-address-error" className="org-field-error" role="alert">
              {errors.address.message}
            </p>
          )}
        </div>

        {failure && (
          <p className="org-form-error" role="alert">
            {failure}
          </p>
        )}
        <div className="org-dialog-actions">
          <button type="button" className="outline-action" disabled={busy} onClick={close}>
            Cancelar
          </button>
          <button type="submit" disabled={busy}>
            {busy ? 'Guardando…' : campus ? 'Guardar cambios' : 'Crear sede'}
          </button>
        </div>
      </form>
    </dialog>
  )
}
