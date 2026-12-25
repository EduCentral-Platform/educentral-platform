import { useState } from 'react'
import { z } from 'zod'
import { useQuery } from '@tanstack/react-query'
import { assignmentSchema } from '../assignments/assignments.types'
import { Workspace } from '../sessions/Workspace'
import { pages, errorText, sessionRow } from '../sessions/sessions'
import { agenda, week } from './calendar'
const period = z.object({
  id: z.uuid(),
  name: z.string(),
  start_date: z.iso.date(),
  end_date: z.iso.date(),
  status: z.string(),
})
export function CalendarPage() {
  return (
    <Workspace title="Agenda semanal" permission="sessions.read">
      {(_, scope) => <Calendar scope={scope} />}
    </Workspace>
  )
}
function Calendar({ scope }: { scope: string }) {
  const [today] = useState(() =>
    new Intl.DateTimeFormat('sv-SE', { timeZone: 'America/Bogota' }).format(new Date()),
  )
  const [offset, setOffset] = useState(0)
  const [group, setGroup] = useState('')
  const [teacher, setTeacher] = useState('')
  const days = week(today, offset)
  const sessions = useQuery({
    queryKey: ['sessions', scope, days[0]],
    queryFn: ({ signal }) =>
      pages('/class-sessions', sessionRow, signal, { from: days[0], to: days[6] }),
  })
  const courses = useQuery({
    queryKey: ['courses', scope],
    queryFn: ({ signal }) => pages('/assignments', assignmentSchema, signal),
  })
  const terms = useQuery({
    queryKey: ['calendar-periods', scope],
    queryFn: ({ signal }) => pages('/periods', period, signal),
  })
  const rows = agenda(sessions.data ?? [], courses.data ?? []).filter(
    (r) =>
      (!group || r.course?.group_id === group) &&
      (!teacher || r.course?.teacher_membership_id === teacher),
  )
  return (
    <>
      <div className="flex flex-wrap gap-2">
        {['Anterior', 'Esta semana', 'Siguiente'].map((label, i) => (
          <button key={label} onClick={() => setOffset(i === 1 ? 0 : offset + i - 1)}>
            {label}
          </button>
        ))}
      </div>
      <h2 className="font-bold">
        {days[0]} — {days[6]}
      </h2>
      {terms.isError ? (
        <p role="alert">Periodos · {errorText(terms.error)}</p>
      ) : (
        terms.data
          ?.filter(
            (t) => t.status !== 'inactive' && t.start_date <= days[6] && t.end_date >= days[0],
          )
          .map((t) => (
            <p key={t.id}>
              {t.name} · {t.start_date} — {t.end_date}
            </p>
          ))
      )}
      {courses.isError ? (
        <p role="alert">Sin filtros ni verificación de cruces. {errorText(courses.error)}</p>
      ) : (
        <div className="flex flex-wrap gap-4">
          <label>
            Grupo
            <select value={group} onChange={(e) => setGroup(e.target.value)}>
              <option value="">Todos</option>
              {Array.from(new Set(courses.data?.map((c) => c.group_id))).map((id) => (
                <option key={id} value={id}>
                  {id.slice(0, 8)}
                </option>
              ))}
            </select>
          </label>
          <label>
            Docente
            <select value={teacher} onChange={(e) => setTeacher(e.target.value)}>
              <option value="">Todos</option>
              {Array.from(new Set(courses.data?.map((c) => c.teacher_membership_id))).map((id) => (
                <option key={id} value={id}>
                  {id.slice(0, 8)}
                </option>
              ))}
            </select>
          </label>
        </div>
      )}
      {sessions.isError ? (
        <p role="alert">{errorText(sessions.error)}</p>
      ) : sessions.isPending || courses.isPending ? (
        <p role="status">Cargando semana…</p>
      ) : !rows.length ? (
        <p>Sin sesiones para esta selección.</p>
      ) : (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {days.map((day, i) => (
            <article key={day} className="rounded-xl border border-slate-200 p-3">
              <h3 className="font-bold">
                {['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom'][i]} {day.slice(5)}
              </h3>
              {rows
                .filter((r) => r.session_date === day)
                .map((r) => (
                  <div className="mt-3 rounded-lg bg-blue-50 p-2 text-sm" key={r.id}>
                    <strong>Bloque {r.block}</strong>
                    {r.course ? (
                      <p>
                        Grupo {r.course.group_id.slice(0, 8)} · Docente{' '}
                        {r.course.teacher_membership_id.slice(0, 8)}
                      </p>
                    ) : (
                      <p>Asignación sin detalle</p>
                    )}
                    {!!r.conflicts.length && (
                      <p role="alert">Posible cruce de {r.conflicts.join(' y ')}</p>
                    )}
                  </div>
                ))}
            </article>
          ))}
        </div>
      )}
    </>
  )
}
