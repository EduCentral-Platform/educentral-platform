import { afterEach, expect, it, vi } from 'vitest'

import { destination, login, loginSchema } from './login'

it('identifica ambos campos obligatorios', () => {
  const result = loginSchema.safeParse({ email: '  ', password: '' })
  expect(result.error?.issues.map((issue) => issue.path)).toEqual([['email'], ['password']])
})

it.each(['usuario', 'a@', 'a b@colegio.edu'])('rechaza el correo %s', (email) => {
  expect(loginSchema.safeParse({ email, password: 'abcdefgh' }).success).toBe(false)
})

it('aplica los límites del contrato de inicio de sesión', () => {
  const email = 'usuario@colegio.edu'
  expect(loginSchema.safeParse({ email, password: 'x'.repeat(257) }).success).toBe(false)
  expect(loginSchema.safeParse({ email, password: 'x' }).success).toBe(true)
})

it('normaliza el correo y conserva la contraseña exacta', () => {
  const password = ' clave con espacios '
  expect(loginSchema.parse({ email: ' usuario@colegio.edu ', password })).toEqual({
    email: 'usuario@colegio.edu',
    password,
  })
})

const credentials = { email: 'usuario@example.org', password: ' clave ' }
const token = 'a'.repeat(32)
const id = '11111111-1111-4111-8111-111111111111'
const profile = {
  user_id: id,
  full_name: 'Demo',
  active_institution_id: id,
  institutions: [{ id, name: 'Colegio' }],
  csrf_token: 'b'.repeat(32),
  effective_grants: [{ permission_code: 'users.manage', scope: 'institution' }],
}
afterEach(() => {
  vi.unstubAllGlobals()
})

it('envía las cookies y el CSRF de preautenticación y recibe el perfil', async () => {
  const request = vi
    .fn<typeof fetch>()
    .mockResolvedValueOnce(Response.json({ csrf_token: token }))
    .mockResolvedValueOnce(Response.json(profile))
  vi.stubGlobal('fetch', request)
  await expect(login(credentials)).resolves.toEqual(profile)
  expect(request).toHaveBeenNthCalledWith(
    1,
    '/api/v1/auth/csrf',
    expect.objectContaining({ credentials: 'include' }),
  )
  expect(request).toHaveBeenNthCalledWith(
    2,
    '/api/v1/auth/login',
    expect.objectContaining({
      credentials: 'include',
      method: 'POST',
      body: JSON.stringify(credentials),
    }),
  )
  expect(new Headers(request.mock.calls[1][1]?.headers).get('X-CSRF-Token')).toBe(token)
})
it.each([
  [401, 'invalid'],
  [403, 'csrf'],
  [422, 'validation'],
  [429, 'limited'],
  [500, 'unavailable'],
] as const)('maneja HTTP %i', async (status, error) => {
  vi.stubGlobal(
    'fetch',
    vi
      .fn()
      .mockResolvedValueOnce(Response.json({ csrf_token: token }))
      .mockResolvedValueOnce(Response.json({}, { status })),
  )
  await expect(login(credentials)).resolves.toBe(error)
})
it('detiene el acceso si falla la conexión', async () => {
  const request = vi.fn().mockRejectedValue(new TypeError())
  vi.stubGlobal('fetch', request)
  await expect(login(credentials)).resolves.toBe('connection')
  expect(request).toHaveBeenCalledTimes(1)
})
it('usa solo permisos institucionales y evita priorizar módulos', () => {
  expect(destination(profile)).toBe('/admin/usuarios')
  expect(destination({ ...profile, active_institution_id: null })).toBe('/')
  expect(
    destination({
      ...profile,
      effective_grants: [{ permission_code: 'users.manage', scope: 'own' }],
    }),
  ).toBe('/')
  expect(
    destination({
      ...profile,
      effective_grants: [
        ...profile.effective_grants,
        { permission_code: 'roles.manage', scope: 'institution' },
      ],
    }),
  ).toBe('/')
  expect(
    destination({
      ...profile,
      effective_grants: [{ permission_code: 'institution.manage', scope: 'institution' }],
    }),
  ).toBe('/admin/institucion')
  expect(
    destination({
      ...profile,
      effective_grants: [{ permission_code: 'institution.read', scope: 'institution' }],
    }),
  ).toBe('/')
})
