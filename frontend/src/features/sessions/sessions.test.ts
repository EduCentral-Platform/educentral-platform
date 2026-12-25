import { it, expect } from 'vitest'
import { creation, overdue, reasonSchema, sessionRow } from './sessions'
it('excluye sesiones canceladas y sin fecha límite de las vencidas', () => {
  const id = '11111111-1111-4111-8111-111111111111'
  const row = sessionRow.parse({
    id,
    assignment_id: id,
    block: 1,
    version: 1,
    session_date: '2026-10-01',
    status: 'scheduled',
    deadline_at: '2026-10-01T17:00:00Z',
    confirmed_at: null,
    cancelled_reason: null,
  })
  const now = Date.parse('2026-10-02')
  expect(overdue(row, now)).toBe(true)
  expect(overdue({ ...row, status: 'cancelled' }, now)).toBe(false)
  expect(overdue({ ...row, deadline_at: null }, now)).toBe(false)
  expect(creation.safeParse({ ...row, block: 0 }).success).toBe(false)
  expect(reasonSchema.safeParse('  ').success).toBe(false)
})
