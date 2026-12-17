import { api, isApiError } from '../../lib/api/apiClient'
import {
  memberSchema,
  membersSchema,
  rolesSchema,
  selectionSchema,
  sessionSchema,
  type Registration,
  type Role,
} from './users.types'

// EDU-10 OpenAPI 0.1.0-review. La sesión determina la institución en todas las operaciones.
export async function readSession(signal?: AbortSignal) {
  return sessionSchema.parse(await api.get('/auth/me', { signal }))
}

export async function listMembers(offset: number, signal: AbortSignal) {
  return membersSchema.parse(await api.get('/users', { params: { limit: 50, offset }, signal }))
}

export async function getMember(id: string, signal: AbortSignal) {
  return memberSchema.parse(await api.get('/users/' + id, { signal }))
}

export async function listRoles(signal: AbortSignal) {
  const roles: Role[] = []
  while (true) {
    const page = rolesSchema.parse(
      await api.get('/roles', { params: { limit: 100, offset: roles.length }, signal }),
    )
    if (page.offset !== roles.length || (!page.items.length && roles.length < page.total))
      throw new Error('Catálogo incompleto')
    roles.push(...page.items)
    if (roles.length >= page.total) return roles
  }
}

export function membershipActions(token: string) {
  const options = { headers: { 'X-CSRF-Token': token } }
  return {
    async register(values: Registration) {
      return memberSchema.parse(await api.post('/users', values, options))
    },
    async activate(id: string) {
      return memberSchema.parse(await api.patch('/users/' + id, { status: 'active' }, options))
    },
    async deactivate(id: string) {
      const result = await api.delete<unknown>('/users/' + id, options)
      if (result !== undefined) throw new Error('Se esperaba una respuesta 204')
    },
    async replaceRoles(id: string, ids: string[]) {
      return memberSchema.parse(
        await api.put('/users/' + id + '/roles', { role_ids: selectionSchema.parse(ids) }, options),
      )
    },
  }
}

export function requiresLogin(error: unknown) {
  return isApiError(error) && error.status === 401
}

export function errorText(error: unknown) {
  if (!isApiError(error))
    return 'No se pudo consultar el servicio. Revisa la conexión e inténtalo de nuevo.'
  if (error.status === 401) return 'Inicia sesión para continuar.'
  if (error.code === 'CSRF_INVALID')
    return 'La sesión cambió. Actualiza la página antes de continuar.'
  if (error.code === 'INSTITUTION_REQUIRED')
    return 'Selecciona una institución activa para continuar.'
  if (error.status === 403)
    return 'No tienes permiso para realizar esta acción en la institución activa.'
  if (error.code === 'LAST_ADMIN')
    return 'Debe quedar al menos un administrador activo. Asigna otro antes de continuar.'
  if (error.code === 'DUPLICATE')
    return 'El correo o la membresía ya están registrados. Revisa los datos.'
  if (error.status === 409)
    return 'No se pudo completar el cambio. Comprueba los datos y las vinculaciones vigentes.'
  if (error.status === 422) return 'Revisa los campos. El servidor no pudo validar los datos.'
  if (error.status === 429)
    return 'Demasiados intentos. Espera un momento antes de volver a intentarlo.'
  if (error.status === 404 && error.code === 'NOT_FOUND')
    return 'El registro ya no está disponible.'
  return 'Servicio no disponible. Inténtalo de nuevo más tarde.'
}
