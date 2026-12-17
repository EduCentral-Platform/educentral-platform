import { z } from 'zod'
import type { Session } from '../users/users.types'

export const labels = {
  present: 'Presente',
  absent: 'Ausente',
  late: 'Tardanza',
  justified: 'Justificada',
}
export const statuses = z.enum(['present', 'absent', 'late', 'justified'])
const state = z.enum(['scheduled', 'completed', 'cancelled'])
const version = z.int().positive()
const row = z.object({
  enrollment_id: z.uuid(),
  student_name: z.string().min(1),
  status: statuses.nullable(),
  note: z.string().nullable(),
})
const pagination = z.object({
  total: z.int().nonnegative(),
  offset: z.int().nonnegative(),
  limit: z.int().min(1).max(100),
})
export const page = pagination.extend({
  session_id: z.uuid(),
  version,
  status: state,
  items: z.array(row),
})
export const sessionDetails = z.object({
  id: z.uuid(),
  version,
  status: state,
  session_date: z.iso.date(),
  block: z.int().positive(),
  confirmed_at: z.iso.datetime({ offset: true }).nullable(),
})
export const result = z.object({
  session_id: z.uuid(),
  version,
  status: state,
  confirmed_at: z.iso.datetime({ offset: true }).nullable(),
  affected_count: z.int().nonnegative(),
})
export const events = pagination.extend({
  items: z.array(
    z.object({
      id: z.uuid(),
      entity_id: z.uuid().nullable(),
      actor_user_id: z.uuid().nullable(),
      action: z.string(),
      created_at: z.iso.datetime({ offset: true }),
      result: z.enum(['success', 'denied', 'error']),
    }),
  ),
})
export type Row = z.infer<typeof row>
export type Attendance = z.infer<typeof page>
export const reasonSchema = z
  .string()
  .trim()
  .min(1, 'Escribe el motivo de la corrección.')
  .max(500, 'Máximo 500 caracteres.')
export function correction(previous: Row, status: string, reason: string) {
  const next = statuses.parse(status)
  if (previous.status === next) throw new Error('Selecciona un estado diferente.')
  return {
    reason: reasonSchema.parse(reason),
    records: [{ enrollment_id: previous.enrollment_id, status: next, note: previous.note }],
  }
}
export type Correction = ReturnType<typeof correction>
export function summarize(items: Row[]) {
  const counts = { present: 0, absent: 0, late: 0, justified: 0, pending: 0 }
  for (const item of items) counts[item.status ?? 'pending']++
  return counts
}
export function permissions(profile: Session) {
  const has = (code: string, scopes: string[]) =>
    profile.institutions.some((i) => i.id === profile.active_institution_id) &&
    profile.effective_grants.some((g) => g.permission_code === code && scopes.includes(g.scope))
  const read = has('attendance.read', ['institution', 'assignment', 'group'])
  return {
    read,
    details: read && has('sessions.read', ['institution', 'assignment', 'group']),
    confirm: read && has('attendance.confirm', ['assignment', 'institution']),
    correct: read && has('attendance.correct', ['institution', 'assignment', 'group']),
    audit: read && has('audit.read', ['institution', 'own']),
  }
}
export function canConfirm(data: Attendance) {
  return (
    data.status === 'scheduled' &&
    data.total > 0 &&
    data.items.length === data.total &&
    data.items.every((item) => item.status !== null)
  )
}
