import { it, expect } from 'vitest'
import { week, agenda } from './calendar'
it('sitúa domingo en su semana incluso al cambiar de año', () => {
  expect(week('2027-01-03')[0]).toBe('2026-12-28')
  expect(week('2027-01-03', 1)[0]).toBe('2027-01-04')
})
it('advierte cruces de docente aun con grupos distintos y omite cancelaciones', () => {
  const row = {
    id: 'a',
    status: 'scheduled' as const,
    session_date: '2026-01-01',
    block: 1,
    assignment_id: 'a',
  }
  const courses = ['a', 'b'].map((id) => ({ id, group_id: id, teacher_membership_id: 't' }))
  const other = { ...row, id: 'b', assignment_id: 'b' }
  expect(agenda([row, other], courses)[0].conflicts).toEqual(['docente'])
  expect(agenda([row, { ...other, status: 'cancelled' }], courses)[0].conflicts).toEqual([])
})
