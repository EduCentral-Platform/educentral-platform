import { useId, useRef } from 'react'

import { useModalDialog } from './useModalDialog'

type Props = {
  title: string
  description: string
  confirmLabel: string
  busyLabel: string
  busy: boolean
  error?: string
  cancel: () => void
  confirm: () => void
}

export function ConfirmDialog({
  title,
  description,
  confirmLabel,
  busyLabel,
  busy,
  error,
  cancel,
  confirm,
}: Props) {
  const ref = useRef<HTMLDialogElement>(null)
  const titleId = useId()
  useModalDialog(ref)

  return (
    <dialog
      ref={ref}
      className="org-dialog"
      aria-labelledby={titleId}
      onCancel={(event) => {
        event.preventDefault()
        if (!busy) cancel()
      }}
    >
      <h2 id={titleId}>{title}</h2>
      <p>{description}</p>
      {error && (
        <p className="org-form-error" role="alert">
          {error}
        </p>
      )}
      <div className="org-dialog-actions">
        <button type="button" className="outline-action" disabled={busy} onClick={cancel}>
          Cancelar
        </button>
        <button type="button" className="danger" disabled={busy} onClick={confirm}>
          {busy ? busyLabel : confirmLabel}
        </button>
      </div>
    </dialog>
  )
}
