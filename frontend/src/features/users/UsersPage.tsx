import { filterMembers } from './users.types'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { Link, Navigate } from 'react-router'
import { LogoutButton } from '../login/LogoutButton'
import logo from '../../assets/educentral.svg'
import { isApiError } from '../../lib/api/apiClient'
import { listMembers, errorText, requiresLogin } from './users.api'
import { useUsersSession } from './useUsersSession'
import { accessFor, type Session } from './users.types'
import { MemberDialog } from './MemberDialog'
import './users.css'

function Notice({
  title,
  description,
  retry,
}: {
  title: string
  description: string
  retry?: () => void
}) {
  return (
    <section className="directory-notice">
      <svg
        width="56"
        height="56"
        viewBox="0 0 56 56"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.6"
        aria-hidden="true"
      >
        <rect x="10" y="6" width="37" height="44" rx="5" />
        <path d="M6 16h9M6 28h9M6 40h9M20 39a10 10 0 0 1 20 0" />
        <circle cx="30" cy="20" r="5.5" />
      </svg>
      <div role="status">
        <h2>{title}</h2>
        <p>{description}</p>
      </div>
      {retry && (
        <button className="outline-action" onClick={retry}>
          Reintentar
        </button>
      )}
    </section>
  )
}

function Directory({ session, institution }: { session: Session; institution: string }) {
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const [offset, setOffset] = useState(0)
  const [selected, setSelected] = useState<string | null | undefined>()
  const [message, setMessage] = useState('')
  const client = useQueryClient()
  const scope = ['users', session.user_id, session.active_institution_id!] as const
  const list = useQuery({
    queryKey: [...scope, 'list', offset],
    queryFn: ({ signal }) => listMembers(offset, signal),
    retry: false,
    gcTime: 0,
  })
  const page = list.data
  function open(id: string | null) {
    setMessage('')
    setSelected(id)
  }
  function done(text: string) {
    setSelected(undefined)
    setMessage(text)
    void client.invalidateQueries({ queryKey: scope })
    void client.invalidateQueries({ queryKey: ['users-session'] })
  }
  if (requiresLogin(list.error)) return <Navigate to="/login" replace />
  if (list.isError)
    return (
      <Notice
        title={
          isApiError(list.error) && list.error.status === 403
            ? 'Acceso restringido'
            : 'No se pudo cargar el directorio'
        }
        description={errorText(list.error)}
        retry={() => void list.refetch()}
      />
    )
  if (!page) return <p role="status">Cargando usuarios…</p>
  const visible = filterMembers(page.items, search, status)
  return (
    <>
      <fieldset className="my-4 flex flex-wrap gap-4">
        <legend>Filtrar esta página</legend>
        <label>
          Nombre o correo
          <input
            className="block rounded border p-2"
            type="search"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </label>
        <label>
          Membresía
          <select
            className="block rounded border p-2"
            value={status}
            onChange={(e) => setStatus(e.target.value)}
          >
            <option value="">Todas</option>
            <option value="active">Activa</option>
            <option value="inactive">Inactiva</option>
          </select>
        </label>
      </fieldset>
      {page.items.length > 0 && !visible.length && (
        <p role="status">Sin coincidencias en esta página.</p>
      )}
      <div className="directory-tools">
        <strong>
          {page.total} {page.total === 1 ? 'usuario' : 'usuarios'}
        </strong>
        <button onClick={() => open(null)}>
          Agregar usuario <span aria-hidden="true">＋</span>
        </button>
      </div>
      {message && (
        <p role="status" className="notice-success">
          {message}
        </p>
      )}
      {!page.items.length ? (
        <Notice
          title={offset ? 'Fin del directorio' : 'Todavía no hay usuarios'}
          description={
            offset
              ? 'Vuelve a la página anterior.'
              : 'Crea una cuenta o vincula una existente a esta institución.'
          }
        />
      ) : (
        <ul>
          {visible.map((member, i) => (
            <li key={member.id}>
              <button className="member-row" onClick={() => open(member.id)}>
                <span className="number">{String(offset + i + 1).padStart(2, '0')}</span>
                <span className="identity">
                  <strong>{member.full_name}</strong>
                  <span>{member.email}</span>
                </span>
                <span className="role-count">
                  {member.role_ids.length} {member.role_ids.length === 1 ? 'rol' : 'roles'}
                </span>
                <span className={'membership ' + member.status}>
                  {member.status === 'active' ? 'Activa' : 'Inactiva'}
                </span>
                <span aria-hidden="true">→</span>
              </button>
            </li>
          ))}
        </ul>
      )}
      {(offset > 0 || page.total > page.limit) && (
        <nav aria-label="Paginación">
          <button
            className="outline-action"
            disabled={!offset}
            onClick={() => setOffset(Math.max(0, offset - page.limit))}
          >
            Anterior
          </button>
          <button
            disabled={offset + page.limit >= page.total}
            onClick={() => setOffset(offset + page.limit)}
          >
            Siguiente
          </button>
        </nav>
      )}
      {selected !== undefined && (
        <MemberDialog
          scope={scope}
          memberId={selected}
          institution={institution}
          canReadRoles={accessFor(session).roles}
          token={session.csrf_token}
          close={() => setSelected(undefined)}
          done={done}
        />
      )}
    </>
  )
}

export function UsersPage() {
  const { session, profile, access } = useUsersSession()
  const institution = access?.institution
  if (requiresLogin(session.error)) return <Navigate to="/login" replace />
  const forbidden = isApiError(session.error) && session.error.status === 403
  return (
    <div className="users-screen">
      <header>
        <div>
          <Link to="/" className="brand">
            <img src={logo} width="34" height="34" alt="" />
            EduCentral
          </Link>
          <nav aria-label="Administración">
            <Link to="/">Inicio</Link>
            <Link to="/admin/usuarios" aria-current="page">
              Usuarios
            </Link>
            {access?.roles && <Link to="/admin/roles">Roles</Link>}
            {access?.institutionRead && <Link to="/admin/institucion">Institución</Link>}
            {profile && <LogoutButton token={profile.csrf_token} />}
          </nav>
          {profile && <span className="profile">{profile.full_name}</span>}
        </div>
      </header>
      <main>
        <div className="eyebrow">Administración</div>
        <h1>
          Usuarios<span>.</span>
        </h1>
        <p>Gestiona las membresías y los roles de docentes y administrativos.</p>
        <div className="institution">
          <span className="eyebrow">Institución activa</span>
          <strong>
            {institution?.name ??
              (session.isPending ? 'Consultando…' : profile ? 'Sin seleccionar' : 'Sin confirmar')}
          </strong>
        </div>
        {session.isPending ? (
          <p role="status">Verificando acceso…</p>
        ) : session.isError ? (
          <Notice
            title={forbidden ? 'Acceso restringido' : 'No se pudo verificar el acceso'}
            description={errorText(session.error)}
            retry={() => void session.refetch()}
          />
        ) : !profile || !institution ? (
          <Notice
            title="Sin institución activa"
            description="Necesitas una membresía activa para consultar el directorio."
          />
        ) : !access.users ? (
          <Notice
            title="Acceso restringido"
            description="No tienes permiso para gestionar usuarios en esta institución."
          />
        ) : (
          <Directory
            key={profile.user_id + institution.id}
            session={profile}
            institution={institution.name}
          />
        )}
      </main>
    </div>
  )
}
