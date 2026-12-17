import { useLayoutEffect, useRef, useState } from 'react'
import { Link } from 'react-router'
import { isApiError } from '../../lib/api/apiClient'
import { errorText } from './attendance.api'
import {
  correction,
  labels,
  reasonSchema,
  statuses,
  type Row,
  type Correction,
} from './attendance.types'

export function AttendanceDialog({
  target,
  name,
  total,
  busy,
  error,
  close,
  save,
}: {
  target: Row | 'confirm'
  name: string
  total: number
  busy: boolean
  error: unknown
  close: () => void
  save: (value?: Correction) => void
}) {
  const dialog = useRef<HTMLDialogElement>(null)
  const reasonField = useRef<HTMLTextAreaElement>(null)
  const [reason, setReason] = useState('')
  const [invalid, setInvalid] = useState(false)
  const [status, setStatus] = useState('')
  const student = target === 'confirm' ? null : target
  const validation = reasonSchema.safeParse(reason)
  useLayoutEffect(() => {
    const element = dialog.current!
    element.showModal()
    return () => element.close()
  }, [])
  return (
    <dialog
      ref={dialog}
      aria-labelledby="review-title"
      onCancel={(event) => {
        event.preventDefault()
        close()
      }}
    >
      <form
        onSubmit={(event) => {
          event.preventDefault()
          if (!student) return save()
          if (!validation.success) {
            setInvalid(true)
            reasonField.current?.focus()
            return
          }
          save(correction(student, status, reason))
        }}
      >
        <h2 id="review-title">{student ? 'Corregir asistencia' : 'Confirmar asistencia'}</h2>
        {student ? (
          <>
            <p>
              <strong>{student.student_name}</strong> ·{' '}
              {student.status ? labels[student.status] : 'Sin marcar'}
            </p>
            <p>Responsable: {name}</p>
            <label>
              Nuevo estado
              <select
                required
                disabled={busy}
                value={status}
                onChange={(e) => setStatus(e.target.value)}
              >
                <option value="">Selecciona un estado</option>
                {statuses.options
                  .filter((s) => s !== student.status)
                  .map((s) => (
                    <option value={s} key={s}>
                      {labels[s]}
                    </option>
                  ))}
              </select>
            </label>
            <label>
              Motivo de la corrección
              <textarea
                ref={reasonField}
                rows={3}
                aria-required="true"
                aria-invalid={invalid && !validation.success}
                aria-describedby="reason-info"
                maxLength={500}
                disabled={busy}
                value={reason}
                onChange={(e) => setReason(e.target.value)}
              />
            </label>
            <p id="reason-info">
              {invalid && !validation.success ? (
                <span role="alert">{validation.error.issues[0].message}</span>
              ) : (
                'Obligatorio'
              )}{' '}
              · {reason.length}/500
            </p>
          </>
        ) : (
          <p>
            Has marcado {total} de {total} estudiantes. Al confirmar, se bloqueará la edición. Las
            correcciones requieren autorización y un motivo.
          </p>
        )}
        {error != null && (
          <p role="alert">
            {errorText(error)}{' '}
            {isApiError(error) && error.status === 401 && <Link to="/login">Ingresar</Link>}
          </p>
        )}
        <footer>
          <button type="button" disabled={busy} onClick={close}>
            Cancelar
          </button>
          <button className="primary" disabled={busy}>
            {busy ? 'Guardando…' : student ? 'Guardar corrección' : 'Confirmar asistencia'}
          </button>
        </footer>
      </form>
    </dialog>
  )
}
