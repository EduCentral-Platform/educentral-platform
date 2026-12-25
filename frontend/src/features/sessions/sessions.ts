import { z } from 'zod'
import { api, isApiError } from '../../lib/api/apiClient'
import type { Session } from '../users/users.types'

export const creation = z.object({
  assignment_id: z.uuid(),
  session_date: z.iso.date(),
  block: z.int().min(1).max(32767),
})
export const sessionRow = creation.extend({
  id: z.uuid(),
  status: z.enum(['scheduled', 'cancelled', 'completed']),
  version: z.int().positive(),
  deadline_at: z.iso.datetime({ offset: true }).nullable(),
  confirmed_at: z.iso.datetime({ offset: true }).nullable(),
  cancelled_reason: z.string().nullable(),
})
export type Lesson = z.infer<typeof sessionRow>
export const reasonSchema = z.string().trim().min(1).max(500)
export function overdue(row: Lesson, now: number) {
  return (
    row.status === 'scheduled' &&
    !row.confirmed_at &&
    !!row.deadline_at &&
    Date.parse(row.deadline_at) < now
  )
}
export const headers = (profile: Session) => ({ 'X-CSRF-Token': profile.csrf_token })
export function errorText(error: unknown) {
  if (isApiError(error)) {
    switch (error.status) {
      case 401:
        return 'Sesión vencida. Inicia sesión de nuevo.'
      case 403:
        return 'No tienes permiso para esta acción.'
      case 404:
        return 'Recurso no disponible.'
      case 409:
        return 'Conflicto de datos. Actualiza antes de continuar.'
      case 422:
        return 'Revisa los campos enviados.'
      case 429:
        return 'Espera antes de volver a intentarlo.'
    }
  }
  return 'No se pudo completar la operación. Inténtalo de nuevo.'
}
export async function pages<T>(
  path: string,
  schema: z.ZodType<T>,
  signal: AbortSignal,
  params: Record<string, string> = {},
) {
  const rows: T[] = []
  for (;;) {
    const page = z
      .object({
        items: z.array(schema),
        offset: z.literal(rows.length),
        total: z.int().nonnegative(),
      })
      .parse(await api.get(path, { signal, params: { ...params, offset: rows.length, limit: 50 } }))
    rows.push(...page.items)
    if (rows.length >= page.total) return rows
    if (!page.items.length) throw new Error('Listado incompleto')
  }
}
