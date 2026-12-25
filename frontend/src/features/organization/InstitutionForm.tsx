import { zodResolver } from '@hookform/resolvers/zod'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useEffect, useState } from 'react'
import { useForm, useWatch } from 'react-hook-form'
import { isApiError } from '../../lib/api/apiClient'
import {
  organizationActions,
  organizationErrorText,
  organizationKeys,
  requiresLogin,
} from './organization.api'
import {
  institutionFormSchema,
  institutionFormValues,
  institutionUpdate,
  type Institution,
  type InstitutionFormValues,
  type InstitutionUpdate,
} from './organization.types'

const COMMON_TIMEZONES = [
  'America/Bogota',
  'America/Mexico_City',
  'America/Lima',
  'America/Panama',
  'America/Caracas',
  'America/Guayaquil',
  'America/Santiago',
  'America/Argentina/Buenos_Aires',
  'America/New_York',
  'Europe/Madrid',
  'UTC',
]

type Props = {
  userId: string
  institutionId: string
  institution: Institution
  token: string
  canManage: boolean
  onSaved: (message: string) => void
  onExpired: () => void
}

export function InstitutionForm({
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
  const [failure, setFailure] = useState('')
  const {
    register,
    handleSubmit,
    reset,
    setValue,
    control,
    formState: { errors, isDirty, isSubmitting },
  } = useForm<InstitutionFormValues>({
    resolver: zodResolver(institutionFormSchema),
    defaultValues: institutionFormValues(institution),
  })
  const mutation = useMutation({
    mutationFn: (payload: InstitutionUpdate) =>
      organizationActions(token).updateInstitution(payload),
  })
  useEffect(() => {
    reset(institutionFormValues(institution))
  }, [institution, reset])

  const disabled = !canManage || mutation.isPending || isSubmitting
  const primaryColor = useWatch({ control, name: 'primary_color' }) ?? ''
  const validColor = /^#[0-9A-Fa-f]{6}$/.test(primaryColor)
  const pickerColor = validColor ? primaryColor : '#090E3F'

  async function submit(values: InstitutionFormValues) {
    setFailure('')
    try {
      const saved = await mutation.mutateAsync(institutionUpdate(values, institution.version))
      client.setQueryData(keys.institution, saved)
      onSaved('Datos de la institución guardados.')
      void client.invalidateQueries({ queryKey: ['users-session'] })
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
      setFailure(organizationErrorText(error))
    }
  }

  return (
    <form
      className="org-card org-form"
      noValidate
      onSubmit={(event) => void handleSubmit(submit)(event)}
      aria-label="Datos de la institución"
    >
      <div className="org-card-heading">
        <h3>Datos institucionales</h3>
        <p>Nombre, identificación, zona horaria y color principal de la institución activa.</p>
      </div>
      <div className="org-form-grid">
        <div className="org-field org-field-full">
          <label htmlFor="institution-name">Nombre de la institución</label>
          <input
            id="institution-name"
            {...register('name')}
            required
            maxLength={160}
            autoComplete="organization"
            disabled={disabled}
            aria-invalid={!!errors.name}
            aria-describedby={errors.name ? 'institution-name-error' : undefined}
          />
          {errors.name && (
            <p id="institution-name-error" className="org-field-error" role="alert">
              {errors.name.message}
            </p>
          )}
        </div>

        <div className="org-field">
          <label htmlFor="institution-legal-name">Razón social (opcional)</label>
          <input
            id="institution-legal-name"
            {...register('legal_name')}
            maxLength={160}
            autoComplete="off"
            disabled={disabled}
            aria-invalid={!!errors.legal_name}
            aria-describedby={errors.legal_name ? 'institution-legal-name-error' : undefined}
          />
          {errors.legal_name && (
            <p id="institution-legal-name-error" className="org-field-error" role="alert">
              {errors.legal_name.message}
            </p>
          )}
        </div>

        <div className="org-field">
          <label htmlFor="institution-nit">NIT (opcional)</label>
          <input
            id="institution-nit"
            {...register('nit')}
            maxLength={20}
            autoComplete="off"
            disabled={disabled}
            aria-invalid={!!errors.nit}
            aria-describedby={errors.nit ? 'institution-nit-error' : undefined}
          />
          {errors.nit && (
            <p id="institution-nit-error" className="org-field-error" role="alert">
              {errors.nit.message}
            </p>
          )}
        </div>

        <div className="org-field">
          <label htmlFor="institution-timezone">Zona horaria (IANA)</label>
          <input
            id="institution-timezone"
            {...register('timezone')}
            list="institution-timezones"
            maxLength={64}
            autoComplete="off"
            disabled={disabled}
            aria-invalid={!!errors.timezone}
            aria-describedby={
              errors.timezone ? 'institution-timezone-error' : 'institution-timezone-hint'
            }
          />
          <datalist id="institution-timezones">
            {COMMON_TIMEZONES.map((zone) => (
              <option key={zone} value={zone} />
            ))}
          </datalist>
          <p id="institution-timezone-hint" className="org-hint">
            Se usa para mostrar fechas y horas locales.
          </p>
          {errors.timezone && (
            <p id="institution-timezone-error" className="org-field-error" role="alert">
              {errors.timezone.message}
            </p>
          )}
        </div>

        <div className="org-field">
          <label htmlFor="institution-color">Color principal (opcional)</label>
          <div className="org-color-row">
            <input
              type="color"
              aria-label="Selector de color principal"
              value={pickerColor}
              onChange={(event) =>
                setValue('primary_color', event.target.value.toUpperCase(), {
                  shouldDirty: true,
                  shouldValidate: true,
                })
              }
              disabled={disabled}
            />
            <input
              id="institution-color"
              {...register('primary_color')}
              placeholder="#090E3F"
              maxLength={7}
              autoComplete="off"
              disabled={disabled}
              aria-invalid={!!errors.primary_color}
              aria-describedby={
                errors.primary_color ? 'institution-color-error' : 'institution-color-hint'
              }
            />
            <span
              className="org-color-preview"
              style={{ backgroundColor: pickerColor }}
              aria-hidden="true"
            />
          </div>
          <p id="institution-color-hint" className="org-hint">
            Formato #RRGGBB. Vacío usa la marca predeterminada.
          </p>
          {errors.primary_color && (
            <p id="institution-color-error" className="org-field-error" role="alert">
              {errors.primary_color.message}
            </p>
          )}
        </div>
      </div>

      {failure && (
        <p className="org-form-error" role="alert">
          {failure}
        </p>
      )}
      {canManage && (
        <div className="org-form-actions">
          <button
            type="button"
            className="outline-action"
            disabled={disabled || !isDirty}
            onClick={() => {
              reset(institutionFormValues(institution))
              setFailure('')
            }}
          >
            Descartar cambios
          </button>
          <button type="submit" disabled={disabled || !isDirty}>
            {mutation.isPending ? 'Guardando…' : 'Guardar institución'}
          </button>
        </div>
      )}
    </form>
  )
}
