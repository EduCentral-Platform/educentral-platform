import { listRoles } from '../roles/roles'
import { afterEach, expect, it, vi } from 'vitest'
import { ApiError } from '../../lib/api/apiClient'
import {
  filterMembers,
  accessFor,
  createSchema,
  linkSchema,
  selectionSchema,
  type Session,
} from './users.types'
import { errorText, listMembers, membershipActions, requiresLogin } from './users.api'

it('solo redirige al login ante un 401 confirmado', () => {
  expect(requiresLogin(new ApiError(401, ''))).toBe(true)
  for (const error of [
    null,
    new TypeError('sin conexión'),
    new ApiError(403, ''),
    new ApiError(500, ''),
  ]) {
    expect(requiresLogin(error)).toBe(false)
  }
})

const id = '11111111-1111-4111-8111-111111111111'
const token = 'x'.repeat(32)
const session: Session = {
  user_id: id,
  full_name: 'Prueba',
  active_institution_id: id,
  institutions: [{ id, name: 'Colegio' }],
  csrf_token: token,
  effective_grants: [{ permission_code: 'users.manage', scope: 'institution' }],
}
const account = {
  full_name: 'Prueba',
  email: 'prueba@example.org',
  initial_password: 'x'.repeat(12),
}
const member = {
  id,
  user_id: id,
  full_name: 'Prueba',
  email: account.email,
  status: 'active',
  role_ids: [],
}
afterEach(() => vi.unstubAllGlobals())

it('separa el permiso de gestionar usuarios del catálogo de roles', () => {
  expect(accessFor(session)).toMatchObject({ users: true, roles: false })
  expect(accessFor({ ...session, active_institution_id: null }).users).toBe(false)
  expect(accessFor({ ...session, institutions: [] }).users).toBe(false)
  expect(
    accessFor({ ...session, effective_grants: [{ permission_code: 'users.manage', scope: 'own' }] })
      .users,
  ).toBe(false)
})

it('aplica permisos institucionales separados para leer y gestionar asignaciones y catálogos', () => {
  const grants = [
    { permission_code: 'assignments.read', scope: 'institution' },
    { permission_code: 'catalog.read', scope: 'institution' },
  ]
  expect(accessFor({ ...session, effective_grants: grants })).toMatchObject({
    assignmentsRead: true,
    assignmentsManage: false,
    catalogRead: true,
  })
  expect(
    accessFor({
      ...session,
      effective_grants: [{ permission_code: 'assignments.manage', scope: 'institution' }],
    }),
  ).toMatchObject({ assignmentsRead: true, assignmentsManage: true, catalogRead: false })
  expect(
    accessFor({
      ...session,
      effective_grants: [{ permission_code: 'assignments.manage', scope: 'assignment' }],
    }).assignmentsManage,
  ).toBe(false)
})

it('valida nombre, correo y contraseña inicial sin enviar la institución', () => {
  expect(createSchema.parse({ ...account, institution_id: id })).toEqual(account)
  for (const bad of [{ full_name: ' ' }, { email: 'a@' }, { initial_password: 'x'.repeat(11) }])
    expect(createSchema.safeParse({ ...account, ...bad }).success).toBe(false)
})
it('vincula con comprobante y descarta credenciales ajenas a la operación', () => {
  expect(linkSchema.parse({ ...account, link_token: token })).toEqual({
    email: account.email,
    link_token: token,
  })
  expect(linkSchema.safeParse({ email: account.email, link_token: 'abc' }).success).toBe(false)
})
it('permite retirar roles pero rechaza identificadores duplicados o inválidos', () => {
  expect(selectionSchema.parse([])).toEqual([])
  expect(selectionSchema.safeParse([id, id]).success).toBe(false)
  expect(selectionSchema.safeParse(['admin']).success).toBe(false)
})
it.each([
  [401, 'AUTH_REQUIRED', 'Inicia sesión'],
  [403, 'FORBIDDEN', 'permiso'],
  [403, 'CSRF_INVALID', 'sesión cambió'],
  [409, 'LAST_ADMIN', 'administrador activo'],
  [409, 'DUPLICATE', 'correo'],
  [409, 'REFERENCE_CONFLICT', 'vinculaciones'],
  [500, 'HTTP_ERROR', 'no disponible'],
] as const)('traduce %s %s sin mostrar detalles internos', (status, code, expected) => {
  const message = errorText(new ApiError(status, 'interno', code))
  expect(message).toContain(expected)
  expect(message).not.toContain('interno')
})
it('distingue una lista vacía de una respuesta inválida', async () => {
  const response = { items: [], offset: 0, limit: 50, total: 0 }
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValueOnce(Response.json(response)).mockResolvedValueOnce(Response.json({})),
  )
  const signal = new AbortController().signal
  await expect(listMembers(0, signal)).resolves.toEqual(response)
  await expect(listMembers(0, signal)).rejects.toThrow()
})
it('rechaza un catálogo truncado para no reemplazar roles a ciegas', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue(Response.json({ items: [], limit: 100, offset: 0, total: 1 })),
  )
  await expect(listRoles(new AbortController().signal)).rejects.toThrow()
})
it('usa la membresía, cookies y CSRF para las escrituras del contrato EDU-10', async () => {
  const fetchMock = vi
    .fn<typeof fetch>()
    .mockImplementation(() => Promise.resolve(Response.json(member)))
  vi.stubGlobal('fetch', fetchMock)
  const actions = membershipActions(token)
  await actions.register(account)
  await actions.activate(id)
  await actions.replaceRoles(id, [id])
  fetchMock.mockResolvedValueOnce(new Response(null, { status: 204 }))
  await actions.deactivate(id)
  const base = '/api/v1/users'
  expect(fetchMock.mock.calls.map(([url, init]) => [url, init?.method, init?.body])).toEqual([
    [base, 'POST', JSON.stringify(account)],
    [base + '/' + id, 'PATCH', JSON.stringify({ status: 'active' })],
    [base + '/' + id + '/roles', 'PUT', JSON.stringify({ role_ids: [id] })],
    [base + '/' + id, 'DELETE', undefined],
  ])
  for (const [, init] of fetchMock.mock.calls) {
    expect(init?.credentials).toBe('include')
    expect(new Headers(init?.headers).get('X-CSRF-Token')).toBe(token)
  }
})

it('combina estado y búsqueda local sin alterar el directorio', () => {
  const member = {
    id,
    user_id: id,
    full_name: 'Prueba',
    email: 'demo@example.invalid',
    role_ids: [],
    status: 'active' as const,
  }
  expect(filterMembers([member], ' PRU ', 'active')).toEqual([member])
  expect(filterMembers([member], 'demo', 'inactive')).toEqual([])
  expect(filterMembers([member], 'demo', '')).toEqual([member])
})
