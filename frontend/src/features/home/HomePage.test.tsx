// @vitest-environment jsdom
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router'
import { afterEach, expect, it, vi } from 'vitest'

import { HomePage } from './HomePage'

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

const id = '11111111-1111-4111-8111-111111111111'

function session(permissions: string[]) {
  return {
    user_id: id,
    full_name: 'Ana',
    active_institution_id: id,
    institutions: [{ id, name: 'Norte' }],
    effective_grants: permissions.map((permission_code) => ({
      permission_code,
      scope: 'institution',
    })),
    csrf_token: 'x'.repeat(32),
  }
}

function mount(profile?: unknown) {
  const fetchMock = vi.fn<typeof globalThis.fetch>().mockImplementation((input) => {
    const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
    if (url === '/api/v1/auth/me') {
      return Promise.resolve(
        profile === undefined
          ? Response.json({ code: 'AUTH_REQUIRED' }, { status: 401 })
          : Response.json(profile),
      )
    }
    if (url === '/api/v1/health') {
      return Promise.resolve(
        Response.json({ status: 'ok', service: 'educentral-api', version: '0.1.0' }),
      )
    }
    return Promise.reject(new Error(`Solicitud inesperada: ${url}`))
  })
  vi.stubGlobal('fetch', fetchMock)
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <HomePage />
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return fetchMock
}

it('adapta las secciones de la landing y dirige los CTA anónimos al login', async () => {
  const fetchMock = mount()

  expect(
    screen.getByRole('heading', {
      level: 1,
      name: 'Gestión escolar e inteligencia académica sin planillas dispersas.',
    }),
  ).toBeTruthy()
  for (const heading of [
    'Cuatro módulos conectados de principio a fin',
    'Claridad para cada perfil de tu institución',
    'Explora el flujo completo de EduCentral',
  ]) {
    expect(screen.getByRole('heading', { name: heading })).toBeTruthy()
  }
  expect(screen.getByText(/97,3\s?%/)).toBeTruthy()
  expect(screen.getByRole('link', { name: 'Iniciar sesión' }).getAttribute('href')).toBe('/login')
  expect(screen.getByRole('link', { name: 'Abrir panel de rectoría' }).getAttribute('href')).toBe(
    '/login',
  )
  expect(screen.getByRole('link', { name: 'Iniciar recorrido' }).getAttribute('href')).toBe(
    '/login',
  )
  for (const name of [
    'Explorar Asistencia',
    'Explorar Calificaciones',
    'Explorar Informes y Boletines',
    'Explorar Asistente',
  ]) {
    expect(screen.getByRole('link', { name }).getAttribute('href')).toBe('/login')
  }
  expect(screen.queryByRole('navigation', { name: 'Accesos de tu sesión' })).toBeNull()
  expect(screen.getAllByRole('link', { name: 'Contáctanos' }).length).toBeGreaterThan(0)

  await screen.findByText(/Servicio activo/)
  const urls = fetchMock.mock.calls.map(([input]) =>
    typeof input === 'string' ? input : input instanceof URL ? input.href : input.url,
  )
  expect(urls).toEqual(expect.arrayContaining(['/api/v1/auth/me', '/api/v1/health']))
})

it('muestra los accesos administrativos condicionales y enlaza el panel autorizado', async () => {
  mount(session(['roles.manage', 'users.manage', 'assignments.manage']))

  await screen.findByRole('button', { name: 'Cerrar sesión' })
  expect(screen.getByRole('link', { name: 'Roles y permisos' }).getAttribute('href')).toBe(
    '/admin/roles',
  )
  expect(screen.getByRole('link', { name: 'Gestionar usuarios' }).getAttribute('href')).toBe(
    '/admin/usuarios',
  )
  expect(screen.getByRole('link', { name: 'Gestionar asignaciones' }).getAttribute('href')).toBe(
    '/admin/asignaciones',
  )
  expect(screen.getByRole('link', { name: 'Abrir panel de rectoría' }).getAttribute('href')).toBe(
    '/admin/roles',
  )
  expect(screen.getByRole('link', { name: 'Panel' }).getAttribute('href')).toBe('/admin/roles')
  expect(screen.queryByRole('link', { name: 'Iniciar sesión' })).toBeNull()
})

it('limita los accesos a los permisos institucionales de la sesión', async () => {
  mount(session(['users.manage']))

  await screen.findByRole('link', { name: 'Gestionar usuarios' })
  expect(screen.queryByRole('link', { name: 'Roles y permisos' })).toBeNull()
  expect(screen.queryByRole('link', { name: 'Gestionar asignaciones' })).toBeNull()
  expect(screen.getByRole('link', { name: 'Abrir panel de rectoría' }).getAttribute('href')).toBe(
    '/admin/usuarios',
  )
  expect(screen.getByRole('link', { name: 'Panel' }).getAttribute('href')).toBe('/admin/usuarios')
})

it('habilita la configuración institucional con permisos de lectura o gestión', async () => {
  mount(session(['institution.manage']))

  await screen.findByRole('link', { name: 'Configurar institución' })
  expect(screen.getByRole('link', { name: 'Configurar institución' }).getAttribute('href')).toBe(
    '/admin/institucion',
  )
  expect(screen.getByRole('link', { name: 'Abrir panel de rectoría' }).getAttribute('href')).toBe(
    '/admin/institucion',
  )
  expect(screen.getByRole('link', { name: 'Panel' }).getAttribute('href')).toBe(
    '/admin/institucion',
  )
  expect(screen.queryByRole('link', { name: 'Gestionar usuarios' })).toBeNull()
})

it('enlaza la configuración académica cuando hay permiso de lectura de catálogos', async () => {
  mount(session(['catalog.read']))

  const link = await screen.findByRole('link', { name: 'Configuración académica' })
  expect(link.getAttribute('href')).toBe('/admin/configuracion-academica')
  expect(screen.getByRole('link', { name: 'Abrir panel de rectoría' }).getAttribute('href')).toBe(
    '/admin/configuracion-academica',
  )
})
