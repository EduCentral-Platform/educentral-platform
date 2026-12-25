import { z } from 'zod'
import { api, isApiError } from '../../lib/api/apiClient'
import { errorText, headers, reasonSchema } from '../sessions/sessions'
import type { Session } from '../users/users.types'
export const period = z.object({
  id: z.uuid(),
  name: z.string(),
  status: z.enum(['planned', 'open', 'closed', 'inactive']),
  version: z.int().positive(),
  start_date: z.iso.date(),
  end_date: z.iso.date(),
})
export type Period = z.infer<typeof period>
export function conflict(error: unknown) {
  if (isApiError(error) && error.code === 'PERIOD_INCOMPLETE') {
    const result = z.object({ pending_count: z.int().nonnegative() }).safeParse(error.details)
    return result.success
      ? 'Cierre bloqueado. Pendientes: ' + String(result.data.pending_count)
      : 'Cierre bloqueado por resultados o configuración pendientes.'
  }
  return errorText(error)
}
export function transition(row: Period, profile: Session) {
  let previous = '',
    key = ''
  return async (reason?: string) => {
    if (row.status !== 'closed' && row.status !== 'open') throw new Error()
    const reopen = row.status === 'closed'
    const body = {
      expected_version: row.version,
      ...(reopen ? { reason: reasonSchema.parse(reason) } : {}),
    }
    const signature = JSON.stringify(body)
    if (signature !== previous) {
      key = crypto.randomUUID()
      previous = signature
    }
    const response = await api.post('/periods/' + row.id + (reopen ? '/reopen' : '/close'), body, {
      headers: { ...headers(profile), 'Idempotency-Key': key },
    })
    if (reopen) {
      period.extend({ id: z.literal(row.id), status: z.literal('open') }).parse(response)
      return 'Periodo reabierto.'
    }
    const revision = z
      .object({ period_id: z.literal(row.id), revision: z.int().positive() })
      .parse(response)
    return 'Periodo cerrado. Revisión ' + String(revision.revision)
  }
}
