import { rolesQuery, type Role } from '../roles/roles'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { isApiError } from '../../lib/api/apiClient'
import { useEffect, useRef, useState } from 'react'
import { useForm, useWatch } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Navigate } from 'react-router'
import { getMember, errorText, membershipActions, requiresLogin } from './users.api'
import {
  createSchema,
  linkSchema,
  selectionSchema,
  type Member,
  type Registration,
} from './users.types'

const registrationSchema = z.discriminatedUnion('kind', [
  createSchema.extend({ kind: z.literal('create') }),
  linkSchema.extend({ kind: z.literal('link') }),
])

function RegistrationForm({ save }: { save: (values: Registration) => void }) {
  const { register, handleSubmit, control, getFieldState, formState } = useForm<
    z.infer<typeof registrationSchema>
  >({
    resolver: zodResolver(registrationSchema),
    defaultValues: { kind: 'create' },
    shouldUnregister: true,
  })
  const create = useWatch({ control, name: 'kind' }) === 'create'
  function field(
    name: 'email' | 'full_name' | 'initial_password' | 'link_token',
    label: string,
    secret = false,
  ) {
    const issue = getFieldState(name, formState).error?.message
    return (
      <div>
        <label htmlFor={name}>{label}</label>
        <input
          {...register(name)}
          id={name}
          type={secret ? 'password' : name === 'email' ? 'email' : 'text'}
          required
          autoComplete={secret ? 'new-password' : 'off'}
          aria-invalid={!!issue}
          aria-describedby={issue ? name + '-error' : undefined}
        />
        {issue && (
          <p role="alert" id={name + '-error'}>
            {issue}
          </p>
        )}
      </div>
    )
  }
  return (
    <form
      noValidate
      onSubmit={(event) =>
        void handleSubmit(({ kind, ...data }) =>
          save(kind === 'create' ? createSchema.parse(data) : linkSchema.parse(data)),
        )(event)
      }
    >
      <label>
        Tipo de alta
        <select {...register('kind')}>
          <option value="create">Crear una cuenta</option>
          <option value="link">Vincular una cuenta existente</option>
        </select>
      </label>
      {create && field('full_name', 'Nombre completo')}
      {field('email', 'Correo institucional')}
      {create ? (
        <div key="password">
          {field('initial_password', 'Contraseña inicial (mínimo 12 caracteres)', true)}
        </div>
      ) : (
        <div key="token">
          {field('link_token', 'Comprobante de vinculación', true)}
          <p>Usa el comprobante de un solo uso emitido para esta cuenta e institución.</p>
        </div>
      )}
      <p>Después del alta podrás asignar roles desde la ficha del usuario.</p>
      <button type="submit">{create ? 'Crear usuario' : 'Vincular cuenta'}</button>
    </form>
  )
}

function RolesForm({
  member,
  roles,
  save,
}: {
  member: Member
  roles: Role[]
  save: (ids: string[]) => void
}) {
  const {
    control,
    setValue,
    handleSubmit,
    formState: { isValid, errors },
  } = useForm({
    resolver: zodResolver(z.object({ role_ids: selectionSchema })),
    defaultValues: { role_ids: member.role_ids },
    mode: 'onChange',
  })
  const ids = useWatch({ control, name: 'role_ids' })
  const changed =
    ids.length !== member.role_ids.length || ids.some((id) => !member.role_ids.includes(id))
  const submit = handleSubmit(({ role_ids }) => {
    if (changed && (role_ids.length || window.confirm('¿Dejar la membresía sin roles?')))
      save(role_ids)
  })
  if (member.role_ids.some((id) => !roles.some((role) => role.id === id)))
    return (
      <p role="alert">Faltan roles en el catálogo. No se pueden reemplazar las asignaciones.</p>
    )
  return (
    <form onSubmit={(event) => void submit(event)}>
      <fieldset>
        <legend>Roles en esta institución</legend>
        {roles.length === 0 && <p>No hay roles disponibles.</p>}
        {roles
          .filter((r) => r.status === 'active' || member.role_ids.includes(r.id))
          .map((role) => (
            <label className="role-choice" key={role.id}>
              <input
                type="checkbox"
                checked={ids.includes(role.id)}
                disabled={role.status === 'inactive'}
                onChange={(e) =>
                  setValue(
                    'role_ids',
                    e.target.checked ? [...ids, role.id] : ids.filter((id) => id !== role.id),
                    { shouldValidate: true },
                  )
                }
              />
              {role.name}
              {role.status === 'inactive' ? ' (inactivo)' : ''}
            </label>
          ))}
      </fieldset>
      {errors.role_ids && <p role="alert">{errors.role_ids.message}</p>}
      {changed && !ids.length && <p>Al guardar, la membresía quedará sin roles.</p>}
      <button disabled={!changed || !isValid}>Guardar roles</button>
    </form>
  )
}

type DialogProps = {
  scope: readonly [string, string, string]
  memberId: string | null
  institution: string
  canReadRoles: boolean
  token: string
  close: () => void
  done: (message: string) => void
}

export function MemberDialog({
  scope,
  memberId,
  institution,
  canReadRoles,
  token,
  close,
  done,
}: DialogProps) {
  const dialog = useRef<HTMLDialogElement>(null)
  const client = useQueryClient()
  const [confirm, setConfirm] = useState(false)
  const [busy, setBusy] = useState(false)
  const lock = useRef(false)
  const [failure, setFailure] = useState('')
  const [expired, setExpired] = useState(false)
  const actions = membershipActions(token)
  const replace = useMutation({
    mutationFn: ({ id, ids }: { id: string; ids: string[] }) => actions.replaceRoles(id, ids),
  })
  useEffect(() => {
    const element = dialog.current!
    element.showModal()
    return () => element.close()
  }, [])
  const detail = useQuery({
    queryKey: [...scope, 'membership', memberId],
    queryFn: ({ signal }) => getMember(memberId!, signal),
    enabled: !!memberId,
    gcTime: 0,
    retry: false,
  })
  const catalog = useQuery({
    ...rolesQuery(scope[1], scope[2]),
    enabled: !!memberId && canReadRoles,
    gcTime: 0,
    retry: false,
  })
  const member = detail.data
  if (expired || requiresLogin(detail.error) || requiresLogin(catalog.error)) {
    return <Navigate to="/login" replace />
  }
  const active = member?.status === 'active'
  async function run(action: () => Promise<unknown>, message: string) {
    if (lock.current) return
    lock.current = true
    setBusy(true)
    setFailure('')
    try {
      await action()
      done(message)
    } catch (error) {
      if (requiresLogin(error)) {
        setExpired(true)
        return
      }
      setFailure(errorText(error))
      if (isApiError(error) && error.status === 403) {
        void client.invalidateQueries({ queryKey: ['users-session'] })
      }
    } finally {
      lock.current = false
      setBusy(false)
    }
  }
  return (
    <dialog
      ref={dialog}
      aria-labelledby="member-title"
      onCancel={(event) => {
        event.preventDefault()
        if (!busy) close()
      }}
    >
      <div className="eyebrow">{institution}</div>
      <h2 id="member-title">
        {!memberId ? 'Agregar usuario' : confirm ? 'Desactivar membresía' : 'Ficha de usuario'}
        <span>.</span>
      </h2>
      <fieldset disabled={busy}>
        {!memberId ? (
          <RegistrationForm
            save={(values) =>
              void run(
                () => actions.register(values),
                'Membresía creada. Abre la ficha para gestionar sus roles.',
              )
            }
          />
        ) : detail.isError ? (
          <p role="alert">{errorText(detail.error)}</p>
        ) : !member ? (
          <p role="status">Consultando usuario…</p>
        ) : (
          <>
            <h3>{member.full_name}</h3>
            <p>{member.email}</p>
            {confirm ? (
              <>
                <p>
                  ¿Desactivar el acceso de esta persona a {institution}? Se conservará el historial
                  de la membresía.
                </p>
                <button
                  type="button"
                  className="danger"
                  onClick={() =>
                    void run(() => actions.deactivate(member.id), 'Membresía desactivada.')
                  }
                >
                  Confirmar desactivación
                </button>
              </>
            ) : (
              <>
                <p>
                  Membresía {active ? 'activa' : 'inactiva'} · {member.role_ids.length} roles
                  asignados
                </p>
                {!canReadRoles ? (
                  <p>Necesitas permiso para consultar el catálogo de roles.</p>
                ) : catalog.isError ? (
                  <p role="alert">Catálogo de roles. {errorText(catalog.error)}</p>
                ) : !catalog.data ? (
                  <p role="status">Cargando roles…</p>
                ) : (
                  <RolesForm
                    roles={catalog.data}
                    member={member}
                    save={(ids) =>
                      void run(
                        () => replace.mutateAsync({ id: member.id, ids }),
                        'Roles actualizados.',
                      )
                    }
                  />
                )}
                {active ? (
                  <button
                    type="button"
                    className="outline-action danger"
                    onClick={() => {
                      setFailure('')
                      setConfirm(true)
                    }}
                  >
                    Desactivar membresía
                  </button>
                ) : (
                  <button
                    type="button"
                    onClick={() =>
                      void run(() => actions.activate(member.id), 'Membresía reactivada.')
                    }
                  >
                    Reactivar membresía
                  </button>
                )}
              </>
            )}
          </>
        )}
        <button type="button" className="outline-action" onClick={close}>
          Cancelar
        </button>
      </fieldset>
      {busy && <p role="status">Guardando cambios…</p>}
      {failure && <p role="alert">{failure}</p>}
    </dialog>
  )
}
