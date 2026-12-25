import { API_BASE_URL, api, isApiError } from '../../lib/api/apiClient'
import {
  campusesSchema,
  campusFormSchema,
  campusSchema,
  institutionSchema,
  logoFormSchema,
  shiftFormSchema,
  shiftSchema,
  shiftsSchema,
  type CampusInput,
  type InstitutionUpdate,
  type ShiftFormValues,
  toApiTime,
} from './organization.types'

const PAGE_SIZE = 100

export function organizationKeys(userId: string, institutionId: string) {
  const base = ['organization', userId, institutionId] as const
  return {
    base,
    institution: [...base, 'institution'] as const,
    campuses: [...base, 'campuses'] as const,
    shifts: (campusId: string) => [...base, 'shifts', campusId] as const,
  }
}

export function institutionLogoUrl(version: number): string {
  const base = API_BASE_URL.replace(/\/+$/, '')
  return `${base}/institution/logo?v=${String(version)}`
}

export async function getInstitution(signal?: AbortSignal) {
  return institutionSchema.parse(await api.get('/institution', { signal }))
}

export async function listCampuses(signal?: AbortSignal) {
  return campusesSchema.parse(
    await api.get('/campuses', { params: { limit: PAGE_SIZE, offset: 0 }, signal }),
  )
}

export async function listShifts(campusId: string, signal?: AbortSignal) {
  return shiftsSchema.parse(
    await api.get('/shifts', {
      params: { campus_id: campusId, limit: PAGE_SIZE, offset: 0 },
      signal,
    }),
  )
}

export function organizationActions(csrfToken: string) {
  const options = { headers: { 'X-CSRF-Token': csrfToken } }
  return {
    async updateInstitution(values: InstitutionUpdate) {
      return institutionSchema.parse(await api.patch('/institution', values, options))
    },
    async uploadLogo(file: File, expectedVersion: number) {
      const parsed = logoFormSchema.parse({ file })
      const body = new FormData()
      body.append('file', parsed.file)
      body.append('expected_version', String(expectedVersion))
      return institutionSchema.parse(await api.post('/institution/logo', body, options))
    },
    async createCampus(values: CampusInput) {
      const body = campusFormSchema.parse({
        name: values.name,
        address: values.address ?? '',
      })
      return campusSchema.parse(
        await api.post('/campuses', { name: body.name, address: body.address || null }, options),
      )
    },
    async updateCampus(id: string, values: { name?: string; address?: string | null }) {
      return campusSchema.parse(
        await api.patch(`/campuses/${encodeURIComponent(id)}`, values, options),
      )
    },
    async setCampusStatus(id: string, status: 'active' | 'inactive') {
      if (status === 'inactive') {
        const result = await api.delete<unknown>(`/campuses/${encodeURIComponent(id)}`, options)
        if (result !== undefined) throw new Error('Se esperaba una respuesta 204.')
        return
      }
      return campusSchema.parse(
        await api.patch(`/campuses/${encodeURIComponent(id)}`, { status: 'active' }, options),
      )
    },
    async createShift(campusId: string, values: ShiftFormValues) {
      const body = shiftFormSchema.parse(values)
      return shiftSchema.parse(
        await api.post(
          '/shifts',
          {
            campus_id: campusId,
            name: body.name,
            start_time: toApiTime(body.start_time),
            end_time: toApiTime(body.end_time),
          },
          options,
        ),
      )
    },
    async updateShift(id: string, values: ShiftFormValues) {
      const body = shiftFormSchema.parse(values)
      return shiftSchema.parse(
        await api.patch(
          `/shifts/${encodeURIComponent(id)}`,
          {
            name: body.name,
            start_time: toApiTime(body.start_time),
            end_time: toApiTime(body.end_time),
          },
          options,
        ),
      )
    },
    async setShiftStatus(id: string, status: 'active' | 'inactive') {
      if (status === 'inactive') {
        const result = await api.delete<unknown>(`/shifts/${encodeURIComponent(id)}`, options)
        if (result !== undefined) throw new Error('Se esperaba una respuesta 204.')
        return
      }
      return shiftSchema.parse(
        await api.patch(`/shifts/${encodeURIComponent(id)}`, { status: 'active' }, options),
      )
    },
  }
}

export function requiresLogin(error: unknown) {
  return isApiError(error) && error.status === 401
}

export function organizationErrorText(error: unknown) {
  if (!isApiError(error)) {
    return 'No se pudo consultar el servicio. Revisa la conexión e inténtalo de nuevo.'
  }
  if (error.code === 'CSRF_INVALID') {
    return 'La sesión cambió. Actualiza la página antes de continuar.'
  }
  if (error.code === 'VERSION_CONFLICT') {
    return 'La configuración fue modificada por otro usuario. Recarga los datos e inténtalo de nuevo.'
  }
  if (error.code === 'DUPLICATE') {
    return 'Ya existe un registro con ese nombre o identificación. Revisa los datos.'
  }
  if (error.code === 'REFERENCE_CONFLICT') {
    return 'La sede está inactiva. Reactívala antes de crear nuevas jornadas.'
  }
  if (error.status === 401) return 'Inicia sesión para continuar.'
  if (error.status === 403)
    return 'No tienes permiso para realizar esta acción en la institución activa.'
  if (error.status === 404) return 'El registro ya no está disponible. Recarga los datos.'
  if (error.status === 409)
    return 'No se pudo completar el cambio por un conflicto con los datos actuales.'
  if (error.status === 422) return 'Revisa los campos. El servidor no pudo validar los datos.'
  if (error.status === 429)
    return 'Demasiados intentos. Espera un momento antes de volver a intentarlo.'
  return 'El servicio no está disponible. Inténtalo de nuevo más tarde.'
}

export function logoErrorText(error: unknown) {
  if (isApiError(error) && error.status === 422) {
    return 'El archivo no es un logo válido. Usa una imagen PNG o JPEG de hasta 2 MiB.'
  }
  return organizationErrorText(error)
}
