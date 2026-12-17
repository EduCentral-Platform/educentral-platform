import { Link, useLocation, useParams } from 'react-router'
import { z } from 'zod'
import logo from '../../assets/educentral.svg'
import { isApiError } from '../../lib/api/apiClient'
import { useUsersSession } from '../users/useUsersSession'
import type { Session } from '../users/users.types'
import { errorText } from './attendance.api'
import { canConfirm, labels, statuses, summarize } from './attendance.types'
import { useAttendanceReview } from './useAttendanceReview'
import { AttendanceDialog } from './AttendanceDialog'
import './attendance.css'

const date = (value: string) =>
  new Date(value).toLocaleString('es-CO', { dateStyle: 'medium', timeStyle: 'short' })
const context = z.object({
  subject: z.string().trim().max(160),
  group: z.string().trim().max(160),
  sessionId: z.uuid(),
  dirty: z.boolean(),
})

function Failure({ error, retry }: { error: unknown; retry: () => void }) {
  return (
    <div role="alert">
      {errorText(error)}{' '}
      {isApiError(error) && error.status === 401 ? (
        <Link to="/login">Ingresar</Link>
      ) : (
        <button onClick={retry}>Reintentar</button>
      )}
    </div>
  )
}

export function AttendanceReviewPage() {
  const id = z.uuid().safeParse(useParams().sessionId)
  const { profile, session } = useUsersSession()
  return (
    <main className="review">
      <header>
        <Link to="/">
          <img src={logo} width="32" alt="" />
          EduCentral
        </Link>
        <span>{profile?.full_name}</span>
      </header>
      {!id.success ? (
        <p role="alert">La sesión indicada no es válida.</p>
      ) : session.isError ? (
        <Failure error={session.error} retry={() => void session.refetch()} />
      ) : !profile ? (
        <p role="status">Consultando permisos…</p>
      ) : (
        <Review
          key={[
            profile.user_id,
            profile.active_institution_id,
            id.data,
            JSON.stringify(profile.effective_grants),
          ].join(':')}
          id={id.data}
          profile={profile}
        />
      )}
    </main>
  )
}
function Review({ id, profile }: { id: string; profile: Session }) {
  const state = context.safeParse(useLocation().state).data
  const source = state?.sessionId === id ? state : null
  const {
    access,
    list,
    meta,
    modal,
    select,
    busy,
    error,
    message,
    save,
    showHistory,
    setHistory,
    audit,
    reload,
    stale,
    confirmedAt,
  } = useAttendanceReview(id, profile)
  if (!access.read)
    return <p role="alert">No tienes permiso para consultar la asistencia de esta institución.</p>
  if (list.isError) return <Failure error={list.error} retry={() => void reload()} />
  if (!list.data) return <p role="status">Cargando asistencia…</p>
  const data = list.data
  const counts = summarize(data.items)
  const completed = data.status === 'completed'
  const cancelled = data.status === 'cancelled'
  const editable = !completed && !cancelled
  const marked = data.total - counts.pending
  const disabled = busy || list.isFetching || stale
  return (
    <>
      <section className="heading">
        <div>
          <p className="review-context">
            {source ? [source.subject, source.group].join(' · ') : 'Panel docente'}
          </p>
          <h1>
            {completed
              ? 'Asistencia confirmada'
              : cancelled
                ? 'Sesión cancelada'
                : 'Revisar asistencia'}
          </h1>
          {meta && (
            <p>
              {new Date(meta.session_date + 'T12:00').toLocaleDateString('es-CO', {
                dateStyle: 'long',
              })}{' '}
              · Bloque {meta.block}
            </p>
          )}
        </div>
        {editable && access.confirm && (
          <button
            className="primary"
            disabled={disabled || !canConfirm(data) || source?.dirty}
            onClick={() => select('confirm')}
          >
            Confirmar asistencia
          </button>
        )}
        {completed && access.audit && (
          <button aria-expanded={showHistory} onClick={() => setHistory(!showHistory)}>
            {showHistory ? 'Ocultar historial' : 'Ver historial'}
          </button>
        )}
      </section>
      {message && <p role="status">{message}</p>}
      {stale && !busy && (
        <div role="alert">
          La versión de la sesión cambió. <button onClick={() => void reload()}>Actualizar</button>
        </div>
      )}
      {completed && (
        <p className="notice">
          Edición bloqueada{confirmedAt ? ' desde ' + date(confirmedAt) : ''}. Las correcciones
          requieren autorización y motivo.
        </p>
      )}
      {editable && source?.dirty && (
        <p role="alert">Vuelve a la lista y guarda el borrador antes de confirmar.</p>
      )}
      {editable && !access.confirm && <p>Solo lectura. No tienes permiso para confirmar.</p>}
      <section className="summary" aria-label="Resumen de asistencia">
        <div className="progress">
          <strong>
            {marked} de {data.total}
          </strong>{' '}
          marcados
          <progress aria-label="Estudiantes marcados" value={marked} max={data.total || 1} />
        </div>
        {([...statuses.options, 'pending'] as const).map((s) => (
          <div key={s}>
            <span className={'dot ' + s}>{s === 'pending' ? 'Sin marcar' : labels[s]}</span>
            <strong>{counts[s]}</strong>
          </div>
        ))}
      </section>
      {showHistory && access.audit && completed && (
        <section className="history">
          <h2>Historial de la sesión</h2>
          {audit.isError ? (
            <Failure error={audit.error} retry={() => void audit.refetch()} />
          ) : audit.isFetching ? (
            <p>Consultando eventos…</p>
          ) : !audit.data?.length ? (
            <p>Sin eventos disponibles para esta sesión.</p>
          ) : (
            audit.data.map((e) => (
              <p key={e.id}>
                {date(e.created_at)} · {e.action} ·{' '}
                {{ success: 'Éxito', denied: 'Denegado', error: 'Error' }[e.result]} ·{' '}
                {e.actor_user_id === profile.user_id
                  ? profile.full_name
                  : (e.actor_user_id ?? 'Sistema')}
              </p>
            ))
          )}
        </section>
      )}
      <section className="roster">
        <h2>
          Estudiantes <small>({data.total})</small>
        </h2>
        {!data.total && <p>No hay matrículas disponibles para esta sesión.</p>}
        {editable && counts.pending > 0 && (
          <p className="warning">
            Falta marcar a{' '}
            {data.items
              .filter((r) => !r.status)
              .map((r) => r.student_name)
              .join(', ')}
            . Vuelve a la lista para completar el borrador.
          </p>
        )}
        <ul>
          {data.items.map((row) => (
            <li key={row.enrollment_id}>
              <strong>{row.student_name}</strong>
              <span className={'dot ' + (row.status ?? 'pending')}>
                {row.status ? labels[row.status] : 'Sin marcar'}
              </span>
              {completed && access.correct && (
                <button
                  disabled={disabled}
                  aria-label={'Corregir asistencia de ' + row.student_name}
                  onClick={() => select(row)}
                >
                  Corregir
                </button>
              )}
            </li>
          ))}
        </ul>
      </section>
      {source ? (
        <button onClick={() => window.history.back()}>Volver a la lista</button>
      ) : (
        <Link to="/">Volver al inicio</Link>
      )}
      {modal && (
        <AttendanceDialog
          target={modal}
          name={profile.full_name}
          total={data.total}
          busy={busy}
          error={error}
          close={() => select(null)}
          save={(change) => void save(change)}
        />
      )}
    </>
  )
}
