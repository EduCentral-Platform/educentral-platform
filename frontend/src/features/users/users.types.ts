import { z } from 'zod'

const id = z.uuid()
const email = z
  .string()
  .trim()
  .max(254, 'Máximo 254 caracteres.')
  .pipe(z.email('Escribe un correo válido.'))
export const createSchema = z.object({
  email,
  full_name: z
    .string()
    .trim()
    .min(1, 'Escribe el nombre completo.')
    .max(160, 'Máximo 160 caracteres.'),
  initial_password: z
    .string()
    .min(12, 'Usa al menos 12 caracteres.')
    .max(256, 'Máximo 256 caracteres.'),
})
export const linkSchema = z.object({
  email,
  link_token: z
    .string()
    .trim()
    .min(32, 'El comprobante debe tener al menos 32 caracteres.')
    .max(512, 'Máximo 512 caracteres.'),
})
export type Registration = z.infer<typeof createSchema> | z.infer<typeof linkSchema>

export const sessionSchema = z.object({
  user_id: id,
  full_name: z.string(),
  active_institution_id: id.nullable(),
  institutions: z.array(z.object({ id, name: z.string() })),
  effective_grants: z.array(z.object({ permission_code: z.string(), scope: z.string() })),
  csrf_token: z.string().min(32),
})
export type Session = z.infer<typeof sessionSchema>
export function accessFor(session: Session) {
  const institution = session.institutions.find((item) => item.id === session.active_institution_id)
  const allows = (code: string) =>
    !!institution &&
    session.effective_grants.some(
      (grant) => grant.permission_code === code && grant.scope === 'institution',
    )
  return {
    institution,
    users: allows('users.manage'),
    roles: allows('roles.manage'),
    assignmentsRead: allows('assignments.read') || allows('assignments.manage'),
    assignmentsManage: allows('assignments.manage'),
    catalogRead: allows('catalog.read'),
    institutionRead: allows('institution.read') || allows('institution.manage'),
    institutionManage: allows('institution.manage'),
  }
}

const status = z.enum(['active', 'inactive'])
export const memberSchema = z.object({
  id,
  user_id: id,
  full_name: z.string(),
  email: z.string(),
  status,
  role_ids: z.array(id),
})
export type Member = z.infer<typeof memberSchema>
const page = z.object({
  limit: z.int().positive(),
  offset: z.int().nonnegative(),
  total: z.int().nonnegative(),
})
export const membersSchema = page.extend({ items: z.array(memberSchema) })
export const selectionSchema = z
  .array(id)
  .max(100, 'Selecciona como máximo 100 roles.')
  .refine((ids) => new Set(ids).size === ids.length, 'Hay roles repetidos.')

export function filterMembers(items: Member[], search: string, status: string) {
  const needle = search.trim().toLocaleLowerCase('es')
  return items.filter(
    (m) =>
      (!status || m.status === status) &&
      [m.full_name, m.email].some((value) => value.toLocaleLowerCase('es').includes(needle)),
  )
}
