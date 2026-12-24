import { useEffect, useRef, useState } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import { Workspace } from '../sessions/Workspace'
import { pages, headers, errorText } from '../sessions/sessions'
import { download } from '../reports/reports'
import type { Session } from '../users/users.types'
import { group, term, revision, enrollment, issue, type Result } from './batch'

export function BulletinsPage() {
  return (
    <Workspace title="Emitir boletines" permission="bulletins.issue">
      {(profile, scope) =>
        profile.effective_grants.some((g) => g.permission_code === 'bulletins.read') ? (
          <Picker {...{ scope, profile }} />
        ) : (
          <p role="alert">Se requiere acceso de lectura a boletines.</p>
        )
      }
    </Workspace>
  )
}
function Picker({ scope, profile }: { scope: string; profile: Session }) {
  const [period, setPeriod] = useState('')
  const [course, setCourse] = useState('')
  const [results, setResults] = useState<Result[]>([])
  const controller = useRef<AbortController | null>(null)
  useEffect(() => () => controller.current?.abort(), [])
  const terms = useQuery({
    queryKey: ['closed', scope],
    queryFn: ({ signal }) => pages('/periods', term, signal, { status: 'closed' }),
  })
  const groups = useQuery({
    queryKey: ['bulletin-groups', scope],
    queryFn: ({ signal }) => pages('/groups', group, signal),
  })
  const chosen = terms.data?.find((p) => p.id === period && p.status === 'closed')
  const batch = useQuery({
    queryKey: ['batch', scope, period, course],
    enabled: !!chosen && !!course,
    refetchOnWindowFocus: false,
    queryFn: async ({ signal }) => {
      if (!chosen) throw new Error()
      const revisions = await pages('/periods/' + period + '/revisions', revision, signal)
      const latest = revisions
        .filter((r) => r.period_id === period)
        .sort((a, b) => b.revision - a.revision)[0]
      if (!latest) throw new Error()
      const list = await pages('/enrollments', enrollment, signal, { group_id: course })
      const ids = list
        .filter(
          (e) =>
            e.group_id === course &&
            e.start_date <= chosen.end_date &&
            (!e.end_date || e.end_date >= chosen.start_date),
        )
        .map((e) => e.id)
      return { latest, ids: [...new Set(ids)] }
    },
  })
  const completed = new Set(results.filter((r) => r.pdf).map((r) => r.member))
  const remaining = batch.data?.ids.filter((id) => !completed.has(id)) ?? []
  const send = useMutation({
    mutationFn: async () => {
      if (!batch.data || !chosen || !remaining.length) return
      const previous = results.filter((r) => r.pdf)
      controller.current = new AbortController()
      await issue(
        remaining,
        batch.data.latest.id,
        headers(profile),
        controller.current.signal,
        (next) => setResults([...previous, ...next]),
      )
    },
  })
  const pdf = useMutation({
    mutationFn: (id: string) => {
      controller.current = new AbortController()
      return download(
        '/bulletins/' + id + '/download',
        'application/pdf',
        'boletin-' + id + '.pdf',
        controller.current.signal,
      )
    },
  })
  const busy = send.isPending || pdf.isPending
  function reset() {
    send.reset()
    pdf.reset()
    setResults([])
  }
  if (terms.isError || groups.isError)
    return <p role="alert">{errorText(terms.error ?? groups.error)}</p>
  if (!terms.data || !groups.data) return <p role="status">Cargando catálogos…</p>
  const closed = terms.data.filter((p) => p.status === 'closed')
  if (!closed.length) return <p>Sin periodos cerrados.</p>
  return (
    <>
      <fieldset disabled={busy} className="grid gap-4 sm:grid-cols-2">
        <label>
          Periodo cerrado
          <select
            value={period}
            onChange={(e) => {
              reset()
              setPeriod(e.target.value)
              setCourse('')
            }}
          >
            <option value="">Selecciona…</option>
            {closed.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Grupo
          <select
            disabled={!chosen}
            value={course}
            onChange={(e) => {
              reset()
              setCourse(e.target.value)
            }}
          >
            <option value="">Selecciona…</option>
            {groups.data
              .filter((g) => g.academic_year_id === chosen?.academic_year_id)
              .map((g) => (
                <option key={g.id} value={g.id}>
                  {g.name}
                </option>
              ))}
          </select>
        </label>
      </fieldset>
      {course &&
        (batch.isError ? (
          <p role="alert">{errorText(batch.error)}</p>
        ) : !batch.data ? (
          <p role="status">Consultando matrículas…</p>
        ) : !batch.data.ids.length ? (
          <p>Sin matrículas durante el periodo.</p>
        ) : (
          <>
            <p role="status">
              Revisión {batch.data.latest.revision} · Emitidos {completed.size} de{' '}
              {batch.data.ids.length} · Errores {results.filter((r) => r.error).length}
            </p>
            <progress
              aria-label="Boletines emitidos"
              max={batch.data.ids.length}
              value={completed.size}
            />
            <div>
              <button
                disabled={busy || !remaining.length}
                onClick={() => {
                  if (window.confirm('¿Emitir ' + String(remaining.length) + ' boletines?'))
                    send.mutate()
                }}
              >
                {send.isPending
                  ? 'Emitiendo…'
                  : results.length
                    ? 'Emitir pendientes'
                    : 'Emitir lote'}
              </button>
            </div>
            {send.isError && <p role="alert">Lote interrumpido. {errorText(send.error)}</p>}
            {pdf.isError && <p role="alert">{errorText(pdf.error)}</p>}
            <ul>
              {results.map((r) => (
                <li
                  className="flex flex-wrap items-center justify-between gap-2 py-2"
                  key={r.member}
                >
                  Matrícula {r.member.slice(0, 8)}
                  {r.pdf ? (
                    <button
                      disabled={busy}
                      onClick={() => {
                        if (r.pdf) pdf.mutate(r.pdf)
                      }}
                    >
                      Descargar PDF
                    </button>
                  ) : (
                    r.error
                  )}
                </li>
              ))}
            </ul>
          </>
        ))}
    </>
  )
}
