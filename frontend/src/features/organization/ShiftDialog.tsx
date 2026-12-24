import { zodResolver } from '@hookform/resolvers/zod'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useId, useRef, useState } from 'react'
import { useForm } from 'react-hook-form'
import { isApiError } from '../../lib/api/apiClient'
import { organizationActions, organizationErrorText, organizationKeys } from './organization.api'
import {
  fromApiTime,
  shiftFormSchema,
  type Shift,
  type ShiftFormValues,
} from './organization.types'
import { useModalDialog } from './useModalDialog'

type Props = {
  shift: Shift | null
  campusId: string
  campusName: string
  userId: string
  institutionId: string
  token: string
  close: () => void
  saved: (message: string) => void
  onExpired: () => void
}

export function ShiftDialog({
  shift,
  campusId,
  campusName,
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
  } = useForm<ShiftFormValues>({
    resolver: zodResolver(shiftFormSchema),
    defaultValues: {
      name: shift?.name ?? '',
      start_time: shift ? fromApiTime(shift.start_time) : '',
      end_time: shift ? fromApiTime(shift.end_time) : '',
    },
  })
  const mutation = useMutation({
    mutationFn: (values: ShiftFormValues) => {
      const actions = organizationActions(token)
      return shift ? actions.updateShift(shift.id, values) : actions.createShift(campusId, values)
    },
  })
  const busy = mutation.isPending || isSubmitting

  async function submit(values: ShiftFormValues) {
    setFailure('')
    try {
      await mutation.mutateAsync(values)
      await client.invalidateQueries({ queryKey: keys.shifts(campusId) })
      saved(shift ? 'Jornada actualizada.' : 'Jornada creada.')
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
        void client.invalidateQueries({ queryKey: keys.shifts(campusId) })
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
      <span className="org-dialog-eyebrow">Jornadas · {campusName}</span>
      <h2 id={titleId}>{shift ? 'Editar jornada' : 'Agregar jornada'}</h2>
      <form
        noValidate
        className="org-dialog-form"
        onSubmit={(event) => void handleSubmit(submit)(event)}
      >
        <div className="org-field">
          <label htmlFor="shift-name">Nombre de la jornada</label>
          <input
            id="shift-name"
            {...register('name')}
            required
            maxLength={120}
            placeholder="Jornada mañana"
            autoComplete="off"
            disabled={busy}
            aria-invalid={!!errors.name}
            aria-describedby={errors.name ? 'shift-name-error' : undefined}
          />
          {errors.name && (
            <p id="shift-name-error" className="org-field-error" role="alert">
              {errors.name.message}
            </p>
          )}
        </div>

        <div className="org-time-row">
          <div className="org-field">
            <label htmlFor="shift-start">Hora de inicio</label>
            <input
              id="shift-start"
              type="time"
              {...register('start_time')}
              disabled={busy}
              aria-invalid={!!errors.start_time}
              aria-describedby={errors.start_time ? 'shift-start-error' : undefined}
            />
            {errors.start_time && (
              <p id="shift-start-error" className="org-field-error" role="alert">
                {errors.start_time.message}
              </p>
            )}
          </div>
          <div className="org-field">
            <label htmlFor="shift-end">Hora de fin</label>
            <input
              id="shift-end"
              type="time"
              {...register('end_time')}
              disabled={busy}
              aria-invalid={!!errors.end_time}
              aria-describedby={errors.end_time ? 'shift-end-error' : undefined}
            />
            {errors.end_time && (
              <p id="shift-end-error" className="org-field-error" role="alert">
                {errors.end_time.message}
              </p>
            )}
          </div>
        </div>
        <p className="org-hint">Horas locales de la institución, sin zona horaria ni UTC.</p>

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
            {busy ? 'Guardando…' : shift ? 'Guardar cambios' : 'Crear jornada'}
          </button>
        </div>
      </form>
    </dialog>
  )
}
