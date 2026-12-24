import type { Lesson } from '../sessions/sessions'
import type { Assignment } from '../assignments/assignments.types'
export function week(date: string, offset = 0) {
  const start = new Date(date + 'T00:00:00Z')
  start.setUTCDate(start.getUTCDate() - ((start.getUTCDay() + 6) % 7) + offset * 7)
  return Array.from({ length: 7 }, (_, i) =>
    new Date(start.getTime() + i * 86400000).toISOString().slice(0, 10),
  )
}
type Course = Pick<Assignment, 'id' | 'group_id' | 'teacher_membership_id'>
export function agenda(
  rows: Pick<Lesson, 'status' | 'session_date' | 'block' | 'assignment_id' | 'id'>[],
  courses: Course[],
) {
  const byId = new Map(courses.map((c) => [c.id, c]))
  const active = rows
    .filter((r) => r.status !== 'cancelled')
    .map((r) => ({ ...r, course: byId.get(r.assignment_id) }))
  const counts = new Map<string, number>()
  const keys = active.map((r) =>
    r.course
      ? ['g' + r.course.group_id, 't' + r.course.teacher_membership_id].map(
          (k) => r.session_date + ':' + String(r.block) + ':' + k,
        )
      : [],
  )
  for (const key of keys.flat()) counts.set(key, (counts.get(key) ?? 0) + 1)
  return active
    .map((r, i) => ({
      ...r,
      conflicts: keys[i].flatMap((key, index) =>
        (counts.get(key) ?? 0) > 1 ? [index ? 'docente' : 'grupo'] : [],
      ),
    }))
    .sort((a, b) => a.block - b.block || a.id.localeCompare(b.id))
}
