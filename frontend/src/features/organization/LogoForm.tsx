import { zodResolver } from '@hookform/resolvers/zod'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useRef, useState } from 'react'
import { useForm, useWatch } from 'react-hook-form'
import brandLogo from '../../assets/educentral.svg'
import { isApiError } from '../../lib/api/apiClient'
import {
  institutionLogoUrl,
  logoErrorText,
  organizationActions,
  organizationKeys,
  requiresLogin,
} from './organization.api'
import { logoFormSchema, type Institution, type LogoFormValues } from './organization.types'

type Props = {
  userId: string
  institutionId: string
  institution: Institution
  token: string
  canManage: boolean
  onSaved: (message: string) => void
  onExpired: () => void
}

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${String(bytes)} B`
  const kib = bytes / 1024
  if (kib < 1024) return `${kib.toFixed(1)} KiB`
  return `${(kib / 1024).toFixed(1)} MiB`
}

export function LogoForm({
  userId,
  institutionId,
  institution,
  token,
  canManage,
  onSaved,
  onExpired,
}: Props) {
  const client = useQueryClient()
  const keys = organizationKeys(userId, institutionId)
  const inputRef = useRef<HTMLInputElement>(null)
  const [failure, setFailure] = useState('')
  const [brokenVersion, setBrokenVersion] = useState<number | null>(null)
  const {
    handleSubmit,
    reset,
    setValue,
    control,
    formState: { errors },
  } = useForm<LogoFormValues>({
    resolver: zodResolver(logoFormSchema),
    defaultValues: { file: undefined as unknown as File },
  })
  const mutation = useMutation({
    mutationFn: (file: File) => organizationActions(token).uploadLogo(file, institution.version),
  })
  const disabled = !canManage || mutation.isPending
  const selected = useWatch({ control, name: 'file' }) as File | undefined
  const logoBroken = brokenVersion === institution.version
  const showServerLogo = institution.has_logo && !logoBroken

  async function submit(values: LogoFormValues) {
    setFailure('')
    try {
      const saved = await mutation.mutateAsync(values.file)
      client.setQueryData(keys.institution, saved)
      reset({ file: undefined as unknown as File })
      if (inputRef.current) inputRef.current.value = ''
      onSaved('Logo institucional actualizado.')
    } catch (error) {
      if (requiresLogin(error)) {
        onExpired()
        return
      }
      if (isApiError(error) && error.status === 403) {
        void client.invalidateQueries({ queryKey: ['users-session'] })
      }
      if (isApiError(error) && error.code === 'VERSION_CONFLICT') {
        void client.invalidateQueries({ queryKey: keys.institution })
      }
      setFailure(logoErrorText(error))
    }
  }

  return (
    <form
      className="org-card org-form org-logo-card"
      noValidate
      onSubmit={(event) => void handleSubmit(submit)(event)}
      aria-label="Logo institucional"
    >
      <div className="org-card-heading">
        <h3>Logo institucional</h3>
        <p>Se muestra en la cabecera y en los documentos oficiales de la institución.</p>
      </div>

      <div className="org-logo-preview">
        <div className="org-logo-frame">
          {showServerLogo ? (
            <img
              key={institution.version}
              src={institutionLogoUrl(institution.version)}
              width={96}
              height={96}
              alt={`Logotipo actual de ${institution.name}`}
              onError={() => setBrokenVersion(institution.version)}
            />
          ) : (
            <img src={brandLogo} width={72} height={72} alt="" aria-hidden="true" />
          )}
        </div>
        <div>
          <strong>{showServerLogo ? 'Logo personalizado' : 'Marca predeterminada'}</strong>
          <p className="org-hint">
            {logoBroken
              ? 'No se pudo cargar el logo actual. Puedes subir uno nuevo.'
              : showServerLogo
                ? 'El logo se descarga con la sesión autenticada.'
                : 'Aún no hay un logo cargado para esta institución.'}
          </p>
        </div>
      </div>

      <div className="org-field">
        <label htmlFor="institution-logo">Archivo de logo</label>
        <input
          ref={inputRef}
          id="institution-logo"
          type="file"
          accept="image/png,image/jpeg"
          disabled={disabled}
          aria-invalid={!!errors.file}
          aria-describedby={errors.file ? 'institution-logo-error' : 'institution-logo-hint'}
          onChange={(event) => {
            const file = event.target.files?.[0]
            setValue('file', file as File, { shouldDirty: true, shouldValidate: true })
            setFailure('')
          }}
        />
        <p id="institution-logo-hint" className="org-hint">
          PNG o JPEG de hasta 2 MiB. El servidor valida y recodifica la imagen.
        </p>
        {selected && !errors.file && (
          <p className="org-selected-file">
            Archivo seleccionado: {selected.name} ({formatBytes(selected.size)})
          </p>
        )}
        {errors.file && (
          <p id="institution-logo-error" className="org-field-error" role="alert">
            {errors.file.message}
          </p>
        )}
      </div>

      {failure && (
        <p className="org-form-error" role="alert">
          {failure}
        </p>
      )}
      {canManage && (
        <div className="org-form-actions">
          <button type="submit" disabled={disabled}>
            {mutation.isPending ? 'Subiendo logo…' : 'Guardar logo'}
          </button>
        </div>
      )}
    </form>
  )
}
