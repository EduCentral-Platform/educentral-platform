import { useLayoutEffect, useRef, useState } from 'react'
import { Link, Navigate, useMatch, useNavigate, useParams } from 'react-router'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, isApiError } from '../../lib/api/apiClient'
import { LogoutButton } from '../login/LogoutButton'
import { useUsersSession } from '../users/useUsersSession'
import { requiresLogin } from '../users/users.api'
import { accessFor, type Session } from '../users/users.types'
import logo from '../../assets/educentral.svg'
import {
  changeRole,
  permissions,
  rolesQuery,
  policy,
  message,
  type Change,
  type Role,
} from './roles'
import { RoleForm } from './RoleForm'
import '../users/users.css'
import './roles.css'

function Expired() {
  const client = useQueryClient()
  useLayoutEffect(() => {
    client.clear()
  }, [client])
  return <Navigate to="/login" replace />
}
export function RolesPage() {
  const { session, profile, access } = useUsersSession()
  const institution = access?.institution
  if (requiresLogin(session.error)) return <Expired />
  return (
    <div className="users-screen roles-screen">
      <header>
        <div>
          <Link className="brand" to="/">
            <img width="34" src={logo} alt="" />
            EduCentral
          </Link>
          <nav aria-label="Administración">
            <Link to="/">Inicio</Link>
            <Link to="/admin/roles" aria-current="page">
              Roles
            </Link>
            {access?.users && <Link to="/admin/usuarios">Usuarios</Link>}
            {access?.institutionRead && <Link to="/admin/institucion">Institución</Link>}
          </nav>
          {profile && (
            <>
              <span className="profile">{profile.full_name}</span>
              <LogoutButton token={profile.csrf_token} />
            </>
          )}
        </div>
      </header>
      <main>
        <div className="eyebrow">Administración</div>
        {session.isPending ? (
          <p role="status">Consultando acceso…</p>
        ) : session.isError ? (
          <div role="alert">
            {message(session.error)}{' '}
            <button onClick={() => void session.refetch()}>Reintentar</button>
          </div>
        ) : !institution || !profile ? (
          <p role="alert">Selecciona una institución activa para continuar.</p>
        ) : !access.roles ? (
          <p role="alert">No tienes permiso para administrar roles en esta institución.</p>
        ) : (
          <Workspace
            key={profile.user_id + institution.id}
            profile={profile}
            institution={institution}
          />
        )}
      </main>
    </div>
  )
}

function Workspace({
  profile,
  institution,
}: {
  profile: Session
  institution: { id: string; name: string }
}) {
  const { roleId } = useParams()
  const create = !!useMatch('/admin/roles/nuevo')
  const edit = !!useMatch('/admin/roles/:roleId/editar')
  const navigate = useNavigate()
  const client = useQueryClient()
  const [selected, setTarget] = useState<string | null>(null)
  const [notice, setNotice] = useState('')
  const roles = useQuery(rolesQuery(profile.user_id, institution.id))
  const catalog = useQuery({
    queryKey: ['permissions', profile.user_id, institution.id],
    queryFn: async ({ signal }) => permissions.parse(await api.get('/permissions', { signal })),
    retry: false,
    gcTime: 0,
  })
  const rules = policy(catalog.data ?? [], profile)
  const target = roles.data?.find((r) => r.id === selected && rules.editable(r))
  const change = useMutation({
    mutationFn: (action: Change) => changeRole(action, profile.csrf_token),
    onSuccess: async (saved, action) => {
      setTarget(null)
      setNotice(
        saved.name +
          ' · ' +
          { create: 'Rol creado', edit: 'Cambios guardados', deactivate: 'Rol desactivado' }[
            action.kind
          ],
      )
      if (action.kind !== 'deactivate') await navigate('/admin/roles', { replace: true })
      await Promise.all([
        roles.refetch(),
        client.invalidateQueries({ queryKey: ['users-session'] }),
        client.invalidateQueries({ queryKey: ['users', profile.user_id, institution.id] }),
      ])
    },
    onError: async (error) => {
      if (!isApiError(error)) return
      if (error.status === 403) await client.invalidateQueries({ queryKey: ['users-session'] })
      if (error.status === 404 || error.code === 'ROLE_INACTIVE') {
        setTarget(null)
        await roles.refetch()
      }
      if (error.code === 'UNKNOWN_PERMISSION') await catalog.refetch()
    },
  })
  const error =
    [roles.error, catalog.error, change.error].find(requiresLogin) ??
    roles.error ??
    catalog.error ??
    change.error
  if (requiresLogin(error)) return <Expired />
  if (roles.isError || catalog.isError)
    return (
      <div role="alert">
        {message(error)}{' '}
        <button
          onClick={() => {
            void roles.refetch()
            void catalog.refetch()
          }}
        >
          Reintentar
        </button>
      </div>
    )
  if (!roles.data || !catalog.data) return <p role="status">Cargando roles y permisos…</p>
  const role = roles.data.find((r) => r.id === roleId)
  const listing = !create && !roleId
  const busy = change.isPending || roles.isFetching || catalog.isFetching
  const failed = change.variables
  const showError =
    failed?.kind === 'create'
      ? create
      : failed?.kind === 'edit'
        ? edit && roleId === failed.id
        : listing
  const alert = error && showError && <p role="alert">{message(error)}</p>
  return (
    <>
      {!listing && (
        <Link className="back" to="/admin/roles">
          ← Roles y permisos
        </Link>
      )}
      <div className="role-tools">
        <div>
          <h1>
            {listing
              ? 'Roles y permisos'
              : create
                ? 'Crear rol'
                : edit
                  ? 'Editar rol'
                  : (role?.name ?? 'Detalle del rol')}
          </h1>
          <p>
            Institución activa · <strong>{institution.name}</strong>
          </p>
        </div>
        {listing && (
          <Link className="create" to="/admin/roles/nuevo">
            Crear rol
          </Link>
        )}
      </div>
      {notice && listing && (
        <p className="notice-success" role="status">
          {notice}
        </p>
      )}
      {!target && alert}
      {listing ? (
        <RoleList
          roles={roles.data}
          editable={rules.editable}
          users={accessFor(profile).users}
          deactivate={(r) => {
            change.reset()
            setNotice('')
            setTarget(r.id)
          }}
          busy={busy}
        />
      ) : roleId && !role ? (
        <p role="alert">El rol no está disponible en esta institución.</p>
      ) : edit && role && !rules.editable(role) ? (
        <p role="alert">Este rol no se puede editar.</p>
      ) : (
        <RoleForm
          key={roleId ? roleId + String(edit) : 'new'}
          role={role}
          busy={busy}
          catalog={catalog.data}
          allowed={rules.allowed}
          save={
            create || edit
              ? (data) =>
                  change.mutate(
                    role ? { kind: 'edit', id: role.id, data } : { kind: 'create', data },
                  )
              : undefined
          }
        />
      )}
      {target && (
        <Deactivate
          role={target}
          busy={busy}
          error={error}
          cancel={() => {
            change.reset()
            setTarget(null)
          }}
          confirm={() => change.mutate({ kind: 'deactivate', id: target.id })}
        />
      )}
    </>
  )
}

function RoleList({
  roles,
  editable,
  users,
  deactivate,
  busy,
}: {
  roles: Role[]
  editable: (r: Role) => boolean
  users: boolean
  deactivate: (r: Role) => void
  busy: boolean
}) {
  const [search, filter] = useState('')
  const [status, setStatus] = useState('')
  const [type, setType] = useState('')
  const visible = roles.filter(
    (r) =>
      r.name.toLowerCase().includes(search.trim().toLowerCase()) &&
      (!status || r.status === status) &&
      (!type || r.is_system === (type === 'base')),
  )
  return (
    <>
      <div className="role-filters">
        <label>
          Buscar rol
          <input
            type="search"
            value={search}
            onChange={(e) => filter(e.target.value)}
            placeholder="Nombre del rol"
          />
        </label>
        <label>
          Estado
          <select value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">Todos</option>
            <option value="active">Activo</option>
            <option value="inactive">Inactivo</option>
          </select>
        </label>
        <label>
          Tipo
          <select value={type} onChange={(e) => setType(e.target.value)}>
            <option value="">Todos</option>
            <option value="base">Base</option>
            <option value="custom">Personalizado</option>
          </select>
        </label>
      </div>
      {!visible.length ? (
        <p role="status">
          {roles.length
            ? 'Sin coincidencias. Revisa los filtros.'
            : 'Todavía no hay roles en esta institución.'}
        </p>
      ) : (
        <ul aria-label="Roles de la institución">
          {visible.map((r) => (
            <li key={r.id} className="role-row">
              <div>
                <strong>{r.name}</strong>
                <small>
                  {r.is_system ? 'Base' : 'Personalizado'} · {r.grants.length}{' '}
                  {r.grants.length === 1 ? 'concesión' : 'concesiones'}
                </small>
              </div>
              <span className={'badge ' + r.status}>
                {r.status === 'active' ? 'Activo' : 'Inactivo'}
              </span>
              <div className="role-actions">
                <Link to={'/admin/roles/' + r.id}>Ver permisos</Link>
                {editable(r) && (
                  <>
                    <Link to={'/admin/roles/' + r.id + '/editar'}>Editar</Link>
                    <button
                      disabled={busy}
                      className="outline-action danger"
                      onClick={() => deactivate(r)}
                    >
                      Desactivar
                    </button>
                  </>
                )}
              </div>
            </li>
          ))}
        </ul>
      )}
      <p className="role-note">
        Los roles base están protegidos. Crea un rol personalizado para delegar permisos
        específicos.
      </p>
      {users && (
        <Link className="back" to="/admin/usuarios">
          Gestionar roles de usuarios →
        </Link>
      )}
    </>
  )
}
function Deactivate({
  role,
  busy,
  error,
  cancel,
  confirm,
}: {
  role: Role
  busy: boolean
  error: unknown
  cancel: () => void
  confirm: () => void
}) {
  const ref = useRef<HTMLDialogElement>(null)
  useLayoutEffect(() => {
    const dialog = ref.current!
    dialog.showModal()
    return () => dialog.close()
  }, [])
  return (
    <dialog
      ref={ref}
      aria-labelledby="deactivate-title"
      onCancel={(e) => {
        e.preventDefault()
        if (!busy) cancel()
      }}
    >
      <h2 id="deactivate-title">Desactivar rol</h2>
      <strong>{role.name}</strong>
      <p>
        Las membresías conservarán su vínculo con el rol, pero dejarán de recibir sus permisos. No
        podrás reactivarlo desde aquí.
      </p>
      {error != null && <p role="alert">{message(error)}</p>}
      <button className="outline-action" disabled={busy} onClick={cancel}>
        Cancelar
      </button>
      <button className="danger" disabled={busy} onClick={confirm}>
        {busy ? 'Desactivando…' : 'Desactivar rol'}
      </button>
    </dialog>
  )
}
