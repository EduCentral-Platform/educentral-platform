// @vitest-environment jsdom
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Routes, Route } from 'react-router'
import { afterEach, expect, it, vi } from 'vitest'
import { RolesPage } from './RolesPage'
import { input, policy, rolesQuery, type Role } from './roles'

const id = crypto.randomUUID()
const manager = { permission_code: 'roles.manage', scope: 'institution' }
const grant = { permission_code: 'attendance.read', scope: 'group' } as const
const session = {
  user_id: crypto.randomUUID(),
  active_institution_id: id,
  full_name: 'Ana',
  institutions: [{ id, name: 'Norte' }],
  effective_grants: [manager, grant],
  csrf_token: 'a'.repeat(32),
}
const catalog = [
  { code: grant.permission_code, description: 'Consultar asistencia', delegable: true },
  { code: manager.permission_code, description: 'Administrar roles', delegable: false },
]
const role: Role = {
  id: crypto.randomUUID(),
  name: 'Consulta',
  is_system: false,
  status: 'active',
  grants: [grant],
}
afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

function mount(
  path = '/admin/roles',
  profile: unknown = session,
  roles: unknown = [role],
  failure?: Response,
) {
  const fetch = vi.fn<typeof globalThis.fetch>().mockImplementation((url, init) => {
    if (init?.method === 'POST') return Promise.resolve(failure ?? Response.json(role))
    if (url === '/api/v1/auth/me')
      return Promise.resolve(profile instanceof Response ? profile : Response.json(profile))
    return Promise.resolve(Response.json(url === '/api/v1/roles' ? roles : catalog))
  })
  vi.stubGlobal('fetch', fetch)
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/admin/roles" element={<RolesPage />} />
          <Route path="/admin/roles/nuevo" element={<RolesPage />} />
          <Route path="/admin/roles/:roleId/editar" element={<RolesPage />} />
          <Route path="/login" element={<p>Inicio de sesión</p>} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return fetch
}
it('acepta nombre recortado, rechaza vacíos, alcances inválidos y pares repetidos', () => {
  expect(input.parse({ name: '  Consulta   ', grants: [] })).toEqual({
    name: 'Consulta',
    grants: [],
  })
  for (const name of ['', '    ', 'x'.repeat(121)])
    expect(input.safeParse({ name, grants: [] }).success).toBe(false)
  expect(input.safeParse({ name: 'A', grants: [grant, grant] }).success).toBe(false)
  expect(input.safeParse({ name: 'A', grants: [{ ...grant, scope: 'campus' }] }).success).toBe(
    false,
  )
})
it('solo delega pares propios o permisos institucionales delegables', () => {
  const rules = policy(catalog, session)
  expect(rules.editable(role)).toBe(true)
  expect(rules.editable({ ...role, is_system: true })).toBe(false)
  expect(rules.editable({ ...role, status: 'inactive' })).toBe(false)
  expect(rules.editable({ ...role, grants: [grant, { ...grant, scope: 'institution' }] })).toBe(
    false,
  )
  expect(rules.allowed({ ...grant, permission_code: 'unknown' })).toBe(false)
  expect(rules.allowed({ ...grant, permission_code: manager.permission_code })).toBe(false)
  expect(
    policy(catalog, {
      ...session,
      effective_grants: [manager, { ...grant, scope: 'institution' }],
    }).allowed(grant),
  ).toBe(true)
  expect(rolesQuery('u', 'a').queryKey).not.toEqual(rolesQuery('u', 'b').queryKey)
})
it('filtra roles y protege las acciones de roles base', async () => {
  const user = userEvent.setup()
  mount('/admin/roles', session, [
    role,
    { ...role, id: crypto.randomUUID(), name: 'Docente', is_system: true },
  ])
  expect(screen.getByRole('status').textContent).toContain('Consultando')
  await screen.findByText('Docente')
  expect(screen.getAllByText('Editar')).toHaveLength(1)
  await user.selectOptions(screen.getByLabelText('Tipo'), 'base')
  expect(screen.queryByText('Desactivar')).toBeNull()
  await user.type(screen.getByLabelText('Buscar rol'), 'abc')
  expect(screen.getByRole('status').textContent).toContain('Sin coincidencias')
})
it('muestra estado vacío', async () => {
  mount('/admin/roles', session, [])
  await screen.findByText(/Todavía no hay roles/)
})
it('deniega la ruta directa sin leer catálogos', async () => {
  const fetch = mount('/admin/roles/nuevo', {
    ...session,
    effective_grants: [{ ...manager, scope: 'group' }],
  })
  await screen.findByText(/No tienes permiso/)
  expect(fetch).toHaveBeenCalledTimes(1)
})
it('no permite editar una concesión superior desde la URL', async () => {
  mount('/admin/roles/' + role.id + '/editar', session, [
    { ...role, grants: [{ ...grant, scope: 'institution' }] },
  ])
  await screen.findByText(/no se puede editar/)
  expect(screen.queryByRole('button', { name: 'Guardar cambios' })).toBeNull()
})
it('redirige una sesión expirada', async () => {
  mount('/admin/roles', Response.json({ code: 'AUTH_REQUIRED' }, { status: 401 }))
  await screen.findByText('Inicio de sesión')
})
it.each([
  [403, 'FORBIDDEN', 'No tienes permiso'],
  [403, 'CSRF_INVALID', 'sesión cambió'],
  [409, 'ROLE_CONFLICT', 'Ya existe'],
  [422, 'UNKNOWN_PERMISSION', 'catálogo cambió'],
] as const)('conserva los datos ante %s %s', async (status, code, text) => {
  const user = userEvent.setup()
  const fetch = mount('/admin/roles/nuevo', session, [], Response.json({ code }, { status }))
  const name = await screen.findByLabelText(/Nombre del rol/)
  const submit = screen.getByRole('button', { name: 'Crear rol' })
  await user.click(submit)
  await screen.findByText('Escribe el nombre del rol.')
  await user.type(name, ' Consulta ')
  expect(screen.getAllByRole('checkbox')).toHaveLength(1)
  await user.click(screen.getByRole('checkbox', { name: /Consultar asistencia · Grupo/ }))
  await user.click(submit)
  await screen.findByText(new RegExp(text))
  expect((name as HTMLInputElement).value).toBe(' Consulta ')
  const posts = fetch.mock.calls.filter(([, init]) => init?.method === 'POST')
  expect(posts).toHaveLength(1)
  const [url, init] = posts[0]
  expect(url).toBe('/api/v1/roles')
  expect(new Headers(init?.headers).get('X-CSRF-Token')).toBe(session.csrf_token)
  expect(init?.body).toBe(JSON.stringify({ name: 'Consulta', grants: [grant] }))
})
