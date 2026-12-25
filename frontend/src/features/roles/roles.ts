import { z } from 'zod'
import { queryOptions } from '@tanstack/react-query'
import { api, isApiError } from '../../lib/api/apiClient'
import type { Session } from '../users/users.types'
import { errorText } from '../users/users.api'

export const scopes = ['institution', 'assignment', 'group', 'own'] as const
export const labels = {
  institution: 'Institución',
  assignment: 'Asignación',
  group: 'Grupo',
  own: 'Propio',
}
const grant = z.object({ permission_code: z.string().min(1), scope: z.enum(scopes) })
export const input = z.object({
  name: z.string().trim().min(1, 'Escribe el nombre del rol.').max(120, 'Máximo 120 caracteres.'),
  grants: z
    .array(grant)
    .refine(
      (gs) => new Set(gs.map((g) => g.scope + ':' + g.permission_code)).size === gs.length,
      'Hay concesiones repetidas.',
    ),
})
const roleSchema = input.extend({
  id: z.uuid(),
  is_system: z.boolean(),
  status: z.enum(['active', 'inactive']),
})
export const permissions = z.array(
  z.object({ code: z.string().min(1), description: z.string(), delegable: z.boolean() }),
)
export type Role = z.infer<typeof roleSchema>
export type Input = z.infer<typeof input>
export type Catalog = z.infer<typeof permissions>
export function policy(catalog: Catalog, profile: Session) {
  const allowed = (g: z.infer<typeof grant>) =>
    catalog.some((p) => p.code === g.permission_code && p.delegable) &&
    profile.effective_grants.some(
      (p) =>
        p.permission_code === g.permission_code &&
        (p.scope === 'institution' || p.scope === g.scope),
    )
  return {
    allowed,
    editable: (r: Role) => !r.is_system && r.status === 'active' && r.grants.every(allowed),
  }
}

export async function listRoles(signal: AbortSignal) {
  return z.array(roleSchema).parse(await api.get('/roles', { signal }))
}
export function rolesQuery(userId: string, institutionId: string) {
  return queryOptions({
    queryKey: ['roles', userId, institutionId],
    queryFn: ({ signal }) => listRoles(signal),
    retry: false,
    gcTime: 0,
  })
}
export type Change =
  | { kind: 'create'; data: Input }
  | { kind: 'edit'; id: string; data: Input }
  | { kind: 'deactivate'; id: string }
export async function changeRole(change: Change, token: string) {
  const options = { headers: { 'X-CSRF-Token': token } }
  if (change.kind === 'create')
    return roleSchema.parse(await api.post('/roles', input.parse(change.data), options))
  const path = '/roles/' + z.uuid().parse(change.id)
  if (change.kind === 'edit')
    return roleSchema.parse(await api.put(path, input.parse(change.data), options))
  return roleSchema.parse(await api.post(path + '/deactivate', undefined, options))
}
export function message(error: unknown) {
  if (isApiError(error)) {
    if (error.code === 'ROLE_CONFLICT') return 'Ya existe un rol con este nombre en la institución.'
    if (error.code === 'ROLE_INACTIVE') return 'El rol se desactivó y ya no se puede editar.'
    if (error.code === 'UNKNOWN_PERMISSION')
      return 'El catálogo cambió. Revisa los permisos seleccionados.'
    if (error.status === 404) return 'El rol ya no está disponible.'
  }
  return errorText(error)
}
