import { useNavigate } from 'react-router'
import { apiRequest, isApiError } from './lib/api/apiClient'
import { useState, type FormEvent } from 'react'

type Scope = 'institution' | 'assignment' | 'group' | 'own'
type Grant = { permission_code: string; scope: Scope }
type Role = { id: string; name: string; status: string; is_system: boolean; grants: Grant[] }
type Permission = { code: string; description: string; delegable: boolean }

const scopes: Scope[] = ['institution', 'assignment', 'group', 'own']

export function RolesPanel() {
  const navigate = useNavigate()
  const [roles, setRoles] = useState<Role[] | null>(null)
  const [permissions, setPermissions] = useState<Permission[]>([])
  const [editing, setEditing] = useState<Role | null>(null)
  const [name, setName] = useState('')
  const [grants, setGrants] = useState<Grant[]>([])
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function run(action: () => Promise<void>) {
    setBusy(true)
    setError('')
    try {
      await action()
    } catch (failure) {
      if (isApiError(failure)) {
        if (failure.status === 401) return void navigate('/login', { replace: true })
        if (failure.status === 403)
          return setError('No tienes permiso para realizar esta operación.')
        if (failure.status === 409)
          return setError('El nombre ya está en uso o el rol está inactivo.')
      }
      setError('No se pudo completar la operación.')
    } finally {
      setBusy(false)
    }
  }

  async function refresh() {
    const [nextRoles, catalog] = await Promise.all([
      apiRequest<Role[]>('roles'),
      apiRequest<Permission[]>('permissions'),
    ])
    setRoles(nextRoles)
    setPermissions(catalog)
  }

  function select(role: Role | null) {
    setEditing(role)
    setName(role?.name ?? '')
    setGrants(role?.grants ?? [])
  }

  async function mutate(path: string, method: 'POST' | 'PUT', body?: unknown) {
    const profile = await apiRequest<{ csrf_token: string }>('auth/me')
    await apiRequest<Role>(path, {
      method,
      headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': profile.csrf_token },
      body,
    })
    select(null)
    await refresh()
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    void run(() =>
      mutate(editing ? `roles/${editing.id}` : 'roles', editing ? 'PUT' : 'POST', { name, grants }),
    )
  }

  return (
    <section className="flex flex-col gap-4 rounded-2xl border border-slate-800 p-6">
      <h2 className="text-xl font-semibold">Roles institucionales</h2>
      <button className="self-start underline" disabled={busy} onClick={() => void run(refresh)}>
        Cargar roles
      </button>
      {error && <p role="alert">{error}</p>}
      {busy && <p role="status">Procesando…</p>}
      {roles && (
        <>
          <ul className="space-y-3">
            {roles.map((role) => (
              <li key={role.id} className="flex flex-wrap items-center gap-3">
                <span>
                  {role.name} · {role.is_system ? 'Base' : 'Personalizado'} ·{' '}
                  {role.status === 'active' ? 'Activo' : 'Inactivo'}
                </span>
                {!role.is_system && role.status === 'active' && (
                  <>
                    <button className="underline" disabled={busy} onClick={() => select(role)}>
                      Editar
                    </button>
                    <button
                      className="underline"
                      disabled={busy}
                      onClick={() => void run(() => mutate(`roles/${role.id}/deactivate`, 'POST'))}
                    >
                      Desactivar
                    </button>
                  </>
                )}
              </li>
            ))}
          </ul>
          <form className="flex flex-col gap-3" onSubmit={submit}>
            <h3>{editing ? 'Editar rol' : 'Crear rol'}</h3>
            <label>
              Nombre
              <input
                className="ml-2 rounded border border-slate-600 px-2"
                required
                maxLength={120}
                value={name}
                onChange={(event) => setName(event.target.value)}
              />
            </label>
            <fieldset disabled={busy}>
              <legend>Catálogo y alcance de permisos</legend>
              {permissions.map((permission) => (
                <div className="my-3" key={permission.code}>
                  <p>{permission.description}</p>
                  {permission.delegable ? (
                    scopes.map((scope) => {
                      const matches = (grant: Grant) =>
                        grant.permission_code === permission.code && grant.scope === scope
                      return (
                        <label className="mr-3 inline-flex gap-1" key={scope}>
                          <input
                            type="checkbox"
                            checked={grants.some(matches)}
                            onChange={(event) => {
                              const checked = event.target.checked
                              setGrants((current) =>
                                checked
                                  ? [...current, { permission_code: permission.code, scope }]
                                  : current.filter((grant) => !matches(grant)),
                              )
                            }}
                          />
                          {scope}
                        </label>
                      )
                    })
                  ) : (
                    <span className="text-slate-400">No delegable</span>
                  )}
                </div>
              ))}
            </fieldset>
            <div className="flex gap-4">
              <button className="underline" disabled={busy} type="submit">
                Guardar rol
              </button>
              {editing && (
                <button className="underline" type="button" onClick={() => select(null)}>
                  Cancelar edición
                </button>
              )}
            </div>
          </form>
        </>
      )}
    </section>
  )
}
