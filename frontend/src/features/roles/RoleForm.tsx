import { useState } from 'react'
import { useForm, useWatch } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { Link } from 'react-router'
import { input, scopes, labels, type Role, type Catalog, type Input, type policy } from './roles'

type Props = {
  role?: Role
  catalog: Catalog
  allowed: ReturnType<typeof policy>['allowed']
  save?: (data: Input) => void
  busy: boolean
}
export function RoleForm({ role, catalog, allowed, save, busy }: Props) {
  const [search, filter] = useState('')
  const {
    control,
    register,
    setValue,
    handleSubmit,
    formState: { errors },
  } = useForm<Input>({
    resolver: zodResolver(input),
    defaultValues: { name: role?.name ?? '', grants: role?.grants ?? [] },
  })
  const grants = useWatch({ control, name: 'grants' })
  const visible = catalog.filter((p) =>
    [p.code, p.description].some((s) => s.toLowerCase().includes(search.trim().toLowerCase())),
  )
  const invalid = grants.some((g) => !allowed(g))
  return (
    <form
      onSubmit={
        save && !busy && !invalid && catalog.length ? handleSubmit(save) : (e) => e.preventDefault()
      }
      noValidate
    >
      {save ? (
        <label>
          Nombre del rol
          <input
            {...register('name')}
            required
            maxLength={120}
            autoComplete="off"
            aria-invalid={!!errors.name}
            aria-describedby="name-help"
            disabled={busy}
          />
          <span id="name-help" role={errors.name ? 'alert' : undefined}>
            {errors.name?.message ?? 'Máximo 120 caracteres.'}
          </span>
        </label>
      ) : (
        <p>
          {role?.is_system
            ? 'Rol base protegido'
            : role?.status === 'inactive'
              ? 'Rol inactivo'
              : 'Solo lectura'}
        </p>
      )}
      <div className="role-tools">
        <h2>
          Permisos{' '}
          <small>
            ({grants.length} {grants.length === 1 ? 'seleccionado' : 'seleccionados'})
          </small>
        </h2>
        <label>
          Buscar permiso
          <input type="search" value={search} onChange={(e) => filter(e.target.value)} />
        </label>
      </div>
      {!visible.length && (
        <p role="status">{catalog.length ? 'Sin coincidencias.' : 'Catálogo vacío.'}</p>
      )}
      <div className="matrix">
        <div className="matrix-head" aria-hidden="true">
          <span>Permiso</span>
          {scopes.map((s) => (
            <span key={s}>{labels[s]}</span>
          ))}
        </div>
        {visible.map((p) => (
          <div className="matrix-row" key={p.code} role="group" aria-label={p.description}>
            <div>
              <strong>{p.description}</strong>
              <small>
                {p.code}
                {!p.delegable ? ' · No delegable' : ''}
              </small>
            </div>
            {scopes.map((scope) => {
              const grant = { permission_code: p.code, scope }
              const match = grants.find((g) => g.permission_code === p.code && g.scope === scope)
              return (
                <label key={scope}>
                  {save && allowed(grant) ? (
                    <input
                      type="checkbox"
                      aria-label={p.description + ' · ' + labels[scope]}
                      checked={!!match}
                      disabled={busy}
                      onChange={(e) =>
                        setValue(
                          'grants',
                          e.target.checked ? [...grants, grant] : grants.filter((g) => g !== match),
                          { shouldDirty: true },
                        )
                      }
                    />
                  ) : (
                    <span>
                      <span className="sr-only">{labels[scope]}: </span>
                      {match ? (
                        'Sí'
                      ) : (
                        <>
                          <span aria-hidden="true">—</span>
                          <span className="sr-only">Sin permiso</span>
                        </>
                      )}
                    </span>
                  )}
                  <span aria-hidden="true" className="scope-name">
                    {labels[scope]}
                  </span>
                </label>
              )
            })}
          </div>
        ))}
      </div>
      {save && (
        <>
          {!grants.length && <p>Este rol no concederá permisos.</p>}
          {invalid && (
            <p role="alert">
              La selección incluye permisos que ya no puedes delegar. Vuelve al listado y revisa el
              rol.
            </p>
          )}
          <div className="role-actions">
            <Link to="/admin/roles">Cancelar</Link>
            <button disabled={busy || invalid || !catalog.length}>
              {busy ? 'Guardando…' : role ? 'Guardar cambios' : 'Crear rol'}
            </button>
          </div>
        </>
      )}
    </form>
  )
}
