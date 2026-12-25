// @vitest-environment jsdom
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router'
import { afterEach, expect, it, vi } from 'vitest'

import type { Session } from '../users/users.types'
import { OrganizationPage } from './OrganizationPage'
import type { Campus, Institution, Shift } from './organization.types'

const institutionId = '11111111-1111-4111-8111-111111111111'
const northId = '22222222-2222-4222-8222-222222222222'
const southId = '33333333-3333-4333-8333-333333333333'
const morningId = '44444444-4444-4444-8444-444444444444'
const token = 'c'.repeat(32)

const managerSession: Session = {
  user_id: '55555555-5555-4555-8555-555555555555',
  full_name: 'Rectora Ana',
  active_institution_id: institutionId,
  institutions: [{ id: institutionId, name: 'Colegio San Rafael' }],
  effective_grants: [{ permission_code: 'institution.manage', scope: 'institution' }],
  csrf_token: token,
}

const baseInstitution: Institution = {
  id: institutionId,
  name: 'Colegio San Rafael',
  legal_name: 'Fundación San Rafael',
  nit: '900123456-7',
  timezone: 'America/Bogota',
  primary_color: '#090E3F',
  slug: 'san-rafael',
  status: 'active',
  has_logo: false,
  version: 3,
}

const northCampus: Campus = {
  id: northId,
  name: 'Sede Norte',
  address: 'Calle 10 # 20-30',
  status: 'active',
}

const southCampus: Campus = {
  id: southId,
  name: 'Sede Sur',
  address: null,
  status: 'inactive',
}

const morningShift: Shift = {
  id: morningId,
  campus_id: northId,
  name: 'Jornada mañana',
  start_time: '06:00:00',
  end_time: '12:00:00',
  status: 'active',
}

type Call = {
  method: string
  path: string
  search: URLSearchParams
  body: unknown
  headers: Headers
}

type Intercept = (call: Call) => Response | undefined

type BackendOptions = {
  session?: Session
  institution?: Institution
  campuses?: Campus[]
  shifts?: Shift[]
}

function makeBackend(options: BackendOptions = {}) {
  const state = {
    session: options.session ?? managerSession,
    institution: { ...(options.institution ?? baseInstitution) },
    campuses: [...(options.campuses ?? [{ ...northCampus }])],
    shifts: [...(options.shifts ?? [{ ...morningShift }])],
  }
  const calls: Call[] = []
  let intercept: Intercept | undefined

  const fetchMock = vi.fn<typeof fetch>(async (input, init) => {
    const raw = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
    const url = new URL(raw, 'http://localhost')
    const method = init?.method ?? 'GET'
    let body: unknown = init?.body
    if (typeof body === 'string') {
      try {
        body = JSON.parse(body) as unknown
      } catch {
        // Conserva el cuerpo original si no es JSON.
      }
    }
    const call: Call = {
      method,
      path: url.pathname,
      search: url.searchParams,
      body,
      headers: new Headers(init?.headers),
    }
    calls.push(call)
    const early = intercept?.(call)
    if (early) return early

    const path = url.pathname.replace(/^\/api\/v1/, '')

    if (method === 'GET' && path === '/auth/me') return Response.json(state.session)

    if (method === 'GET' && path === '/institution') return Response.json(state.institution)

    if (method === 'PATCH' && path === '/institution') {
      const data = body as Record<string, unknown>
      if (data.expected_version !== state.institution.version) {
        return Response.json({ code: 'VERSION_CONFLICT' }, { status: 409 })
      }
      state.institution = {
        ...state.institution,
        name: data.name as string,
        legal_name: data.legal_name as string | null,
        nit: data.nit as string | null,
        timezone: data.timezone as string,
        primary_color: data.primary_color as string | null,
        version: state.institution.version + 1,
      }
      return Response.json(state.institution)
    }

    if (method === 'POST' && path === '/institution/logo') {
      if (!(body instanceof FormData))
        return Response.json({ code: 'INVALID_INPUT' }, { status: 422 })
      if (Number(body.get('expected_version')) !== state.institution.version) {
        return Response.json({ code: 'VERSION_CONFLICT' }, { status: 409 })
      }
      const file = body.get('file')
      if (
        !(file instanceof File) ||
        !['image/png', 'image/jpeg'].includes(file.type) ||
        file.size === 0 ||
        file.size > 2_097_152
      ) {
        return Response.json({ code: 'INVALID_LOGO' }, { status: 422 })
      }
      state.institution = {
        ...state.institution,
        has_logo: true,
        version: state.institution.version + 1,
      }
      return Response.json(state.institution)
    }

    if (method === 'GET' && path === '/campuses') {
      return Response.json({
        items: state.campuses,
        limit: 100,
        offset: 0,
        total: state.campuses.length,
      })
    }

    if (method === 'POST' && path === '/campuses') {
      const data = body as { name: string; address: string | null }
      if (state.campuses.some((campus) => campus.name.toLowerCase() === data.name.toLowerCase())) {
        return Response.json({ code: 'DUPLICATE' }, { status: 409 })
      }
      const campus: Campus = {
        id: crypto.randomUUID(),
        name: data.name,
        address: data.address,
        status: 'active',
      }
      state.campuses.push(campus)
      return Response.json(campus, { status: 201 })
    }

    const campusMatch = /^\/campuses\/([^/]+)$/.exec(path)
    if (campusMatch) {
      const campusId = decodeURIComponent(campusMatch[1])
      const campus = state.campuses.find((item) => item.id === campusId)
      if (!campus) return Response.json({ code: 'NOT_FOUND' }, { status: 404 })
      if (method === 'GET') return Response.json(campus)
      if (method === 'PATCH') {
        const data = body as Partial<Campus>
        if (
          data.name &&
          state.campuses.some(
            (item) => item.id !== campus.id && item.name.toLowerCase() === data.name!.toLowerCase(),
          )
        ) {
          return Response.json({ code: 'DUPLICATE' }, { status: 409 })
        }
        Object.assign(campus, data)
        return Response.json(campus)
      }
      if (method === 'DELETE') {
        campus.status = 'inactive'
        return new Response(null, { status: 204 })
      }
    }

    if (method === 'GET' && path === '/shifts') {
      const campusFilter = url.searchParams.get('campus_id')
      const items = state.shifts.filter(
        (shift) => !campusFilter || shift.campus_id === campusFilter,
      )
      return Response.json({
        items,
        limit: 100,
        offset: 0,
        total: items.length,
      })
    }

    if (method === 'POST' && path === '/shifts') {
      const data = body as {
        campus_id: string
        name: string
        start_time: string
        end_time: string
      }
      const campus = state.campuses.find((item) => item.id === data.campus_id)
      if (!campus) return Response.json({ code: 'NOT_FOUND' }, { status: 404 })
      if (campus.status !== 'active') {
        return Response.json({ code: 'REFERENCE_CONFLICT' }, { status: 409 })
      }
      if (data.end_time <= data.start_time) {
        return Response.json({ code: 'INVALID_INPUT' }, { status: 422 })
      }
      if (
        state.shifts.some(
          (shift) =>
            shift.campus_id === data.campus_id &&
            shift.name.toLowerCase() === data.name.toLowerCase(),
        )
      ) {
        return Response.json({ code: 'DUPLICATE' }, { status: 409 })
      }
      const shift: Shift = {
        id: crypto.randomUUID(),
        campus_id: data.campus_id,
        name: data.name,
        start_time: data.start_time,
        end_time: data.end_time,
        status: 'active',
      }
      state.shifts.push(shift)
      return Response.json(shift, { status: 201 })
    }

    const shiftMatch = /^\/shifts\/([^/]+)$/.exec(path)
    if (shiftMatch) {
      const shiftId = decodeURIComponent(shiftMatch[1])
      const shift = state.shifts.find((item) => item.id === shiftId)
      if (!shift) return Response.json({ code: 'NOT_FOUND' }, { status: 404 })
      if (method === 'GET') return Response.json(shift)
      if (method === 'PATCH') {
        const data = body as Partial<Shift>
        const start = data.start_time ?? shift.start_time
        const end = data.end_time ?? shift.end_time
        if (end <= start) return Response.json({ code: 'INVALID_INPUT' }, { status: 422 })
        Object.assign(shift, data)
        return Response.json(shift)
      }
      if (method === 'DELETE') {
        shift.status = 'inactive'
        return new Response(null, { status: 204 })
      }
    }

    return Promise.reject(new Error(`Solicitud inesperada: ${method} ${url.pathname}`))
  })

  vi.stubGlobal('fetch', fetchMock)
  return {
    state,
    calls,
    fetchMock,
    setIntercept(next: Intercept | undefined) {
      intercept = next
    },
  }
}

function renderPage() {
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter initialEntries={['/admin/institucion']}>
        <Routes>
          <Route path="/admin/institucion" element={<OrganizationPage />} />
          <Route path="/login" element={<p>Inicio de sesión</p>} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

it('carga la configuración y guarda los datos institucionales con versión y CSRF', async () => {
  const user = userEvent.setup()
  const backend = makeBackend()
  renderPage()

  const name = await screen.findByLabelText<HTMLInputElement>('Nombre de la institución')
  expect(name.value).toBe('Colegio San Rafael')
  expect(screen.getByLabelText<HTMLInputElement>('Razón social (opcional)').value).toBe(
    'Fundación San Rafael',
  )
  await screen.findByText('Jornada mañana')

  await user.clear(name)
  await user.type(name, '  Colegio San Rafael Norte  ')
  const nit = screen.getByLabelText('NIT (opcional)')
  await user.clear(nit)
  await user.type(nit, '901.555.222-1')
  const save = screen.getByRole('button', { name: 'Guardar institución' })
  expect((save as HTMLButtonElement).disabled).toBe(false)
  await user.click(save)

  await screen.findByText('Datos de la institución guardados.')
  const first = backend.calls.find(
    (call) => call.method === 'PATCH' && call.path === '/api/v1/institution',
  )
  expect(first?.headers.get('X-CSRF-Token')).toBe(token)
  expect(first?.body).toEqual({
    name: 'Colegio San Rafael Norte',
    legal_name: 'Fundación San Rafael',
    nit: '901.555.222-1',
    timezone: 'America/Bogota',
    primary_color: '#090E3F',
    expected_version: 3,
  })
  expect(name.value).toBe('Colegio San Rafael Norte')
  expect(backend.state.institution.version).toBe(4)

  await user.clear(name)
  await user.type(name, 'Colegio San Rafael Nuevo')
  await user.click(screen.getByRole('button', { name: 'Guardar institución' }))
  await waitFor(() =>
    expect(
      backend.calls.filter(
        (call) => call.method === 'PATCH' && call.path === '/api/v1/institution',
      ),
    ).toHaveLength(2),
  )
  const second = backend.calls.filter(
    (call) => call.method === 'PATCH' && call.path === '/api/v1/institution',
  )[1]
  expect(second.body).toMatchObject({
    name: 'Colegio San Rafael Nuevo',
    expected_version: 4,
  })
})

it('valida el formulario y conserva los datos ante conflictos del servidor', async () => {
  const user = userEvent.setup()
  const backend = makeBackend()
  renderPage()

  const name = await screen.findByLabelText<HTMLInputElement>('Nombre de la institución')
  const timezone = screen.getByLabelText('Zona horaria (IANA)')
  const color = screen.getByLabelText('Color principal (opcional)')
  await user.clear(name)
  await user.clear(timezone)
  await user.type(timezone, 'Marte/Olimpo')
  await user.clear(color)
  await user.type(color, '#12345')
  await user.click(screen.getByRole('button', { name: 'Guardar institución' }))

  await screen.findByText('Escribe el nombre de la institución.')
  expect(screen.getByText(/zona horaria IANA válida/)).toBeTruthy()
  expect(screen.getByText(/color hexadecimal de 6 dígitos/)).toBeTruthy()
  expect(
    backend.calls.some((call) => call.method === 'PATCH' && call.path === '/api/v1/institution'),
  ).toBe(false)

  await user.type(name, 'Colegio San Rafael A')
  await user.clear(timezone)
  await user.type(timezone, 'America/Bogota')
  await user.clear(color)
  await user.type(color, '#090E3F')
  backend.setIntercept((call) =>
    call.method === 'PATCH' && call.path === '/api/v1/institution'
      ? Response.json({ code: 'DUPLICATE', message: 'detalle interno' }, { status: 409 })
      : undefined,
  )
  await user.click(screen.getByRole('button', { name: 'Guardar institución' }))
  await screen.findByText(/Ya existe un registro con ese nombre/)
  expect(screen.queryByText('detalle interno')).toBeNull()
  expect(name.value).toBe('Colegio San Rafael A')

  backend.setIntercept((call) => {
    if (call.method !== 'PATCH' || call.path !== '/api/v1/institution') return undefined
    backend.state.institution.name = 'Colegio San Rafael Actualizado'
    backend.state.institution.version = 4
    return Response.json({ code: 'VERSION_CONFLICT', message: 'detalle interno' }, { status: 409 })
  })
  await user.click(screen.getByRole('button', { name: 'Guardar institución' }))
  await screen.findByText(/modificada por otro usuario/)
  await waitFor(() => expect(name.value).toBe('Colegio San Rafael Actualizado'))
})

it('valida y sube el logo PNG autenticado y muestra el logo vigente', async () => {
  const user = userEvent.setup({ applyAccept: false })
  const backend = makeBackend()
  renderPage()

  const input = await screen.findByLabelText('Archivo de logo')
  await user.click(screen.getByRole('button', { name: 'Guardar logo' }))
  await screen.findByText('Selecciona un archivo PNG o JPEG.')
  expect(
    backend.calls.some(
      (call) => call.method === 'POST' && call.path === '/api/v1/institution/logo',
    ),
  ).toBe(false)

  await user.upload(input, new File(['<svg/>'], 'logo.svg', { type: 'image/svg+xml' }))
  await user.click(screen.getByRole('button', { name: 'Guardar logo' }))
  await screen.findByText('Solo se permiten imágenes PNG o JPEG.')

  await user.upload(
    input,
    new File([new Uint8Array(2_097_153)], 'grande.png', { type: 'image/png' }),
  )
  await user.click(screen.getByRole('button', { name: 'Guardar logo' }))
  await screen.findByText('El logo no puede superar 2 MiB.')

  await user.upload(input, new File([new Uint8Array([1, 2, 3])], 'logo.png', { type: 'image/png' }))
  await screen.findByText('Archivo seleccionado: logo.png (3 B)')
  await user.click(screen.getByRole('button', { name: 'Guardar logo' }))
  await screen.findByText('Logo institucional actualizado.')

  const call = backend.calls.find(
    (item) => item.method === 'POST' && item.path === '/api/v1/institution/logo',
  )
  expect(call?.headers.get('X-CSRF-Token')).toBe(token)
  expect(call?.headers.get('Content-Type')).toBeNull()
  const form = call?.body as FormData
  expect(form.get('expected_version')).toBe('3')
  expect((form.get('file') as File).name).toBe('logo.png')
  const image = await screen.findByRole('img', {
    name: 'Logotipo actual de Colegio San Rafael',
  })
  expect(image.getAttribute('src')).toBe('/api/v1/institution/logo?v=4')
  expect(backend.state.institution.version).toBe(4)

  backend.setIntercept((item) =>
    item.method === 'POST' && item.path === '/api/v1/institution/logo'
      ? Response.json({ code: 'INVALID_LOGO' }, { status: 422 })
      : undefined,
  )
  await user.upload(input, new File([new Uint8Array([9, 8, 7])], 'otro.png', { type: 'image/png' }))
  await user.click(screen.getByRole('button', { name: 'Guardar logo' }))
  await screen.findByText(/El archivo no es un logo válido/)
})

it('crea, edita, desactiva y reactiva sedes con CSRF', async () => {
  const user = userEvent.setup()
  const backend = makeBackend({ shifts: [] })
  renderPage()

  const initialList = await screen.findByRole('list', { name: 'Sedes de la institución' })
  expect(within(initialList).getByText('Sede Norte')).toBeTruthy()
  await user.click(screen.getByRole('button', { name: /Agregar sede/ }))
  let dialog = await screen.findByRole('dialog')
  expect(within(dialog).getByRole('heading', { name: 'Agregar sede' })).toBeTruthy()
  await user.click(within(dialog).getByRole('button', { name: 'Crear sede' }))
  await within(dialog).findByText('Escribe el nombre de la sede.')
  await user.type(within(dialog).getByLabelText('Nombre de la sede'), '  Sede Sur  ')
  await user.type(within(dialog).getByLabelText('Dirección (opcional)'), 'Carrera 5 # 10-20')
  await user.click(within(dialog).getByRole('button', { name: 'Crear sede' }))
  await screen.findByText('Sede creada.')
  await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())

  const campusesList = screen.getByRole('list', { name: 'Sedes de la institución' })
  expect(within(campusesList).getByText('Sede Sur')).toBeTruthy()
  const createCall = backend.calls.find(
    (call) => call.method === 'POST' && call.path === '/api/v1/campuses',
  )
  expect(createCall?.headers.get('X-CSRF-Token')).toBe(token)
  expect(createCall?.body).toEqual({
    name: 'Sede Sur',
    address: 'Carrera 5 # 10-20',
  })

  const created = backend.state.campuses.find((campus) => campus.name === 'Sede Sur')!
  let row = within(campusesList).getByText('Sede Sur').closest('li')!
  await user.click(within(row).getByRole('button', { name: 'Editar' }))
  dialog = await screen.findByRole('dialog')
  const nameInput = within(dialog).getByLabelText<HTMLInputElement>('Nombre de la sede')
  expect(nameInput.value).toBe('Sede Sur')
  await user.clear(nameInput)
  await user.type(nameInput, 'Sede Sur Renovada')
  await user.click(within(dialog).getByRole('button', { name: 'Guardar cambios' }))
  await screen.findByText('Sede actualizada.')
  await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
  const updateCall = backend.calls.find(
    (call) => call.method === 'PATCH' && call.path === `/api/v1/campuses/${created.id}`,
  )
  expect(updateCall?.headers.get('X-CSRF-Token')).toBe(token)
  expect(updateCall?.body).toEqual({
    name: 'Sede Sur Renovada',
    address: 'Carrera 5 # 10-20',
  })

  row = within(campusesList).getByText('Sede Sur Renovada').closest('li')!
  expect(within(row).getByText('Activa')).toBeTruthy()
  await user.click(within(row).getByRole('button', { name: 'Desactivar' }))
  dialog = await screen.findByRole('dialog')
  expect(within(dialog).getByRole('heading', { name: 'Desactivar sede' })).toBeTruthy()
  await user.click(within(dialog).getByRole('button', { name: 'Desactivar sede' }))
  await screen.findByText('Sede desactivada.')
  await waitFor(() => expect(within(row).getByText('Inactiva')).toBeTruthy())
  expect(screen.queryByRole('dialog')).toBeNull()
  expect(
    backend.calls.some(
      (call) => call.method === 'DELETE' && call.path === `/api/v1/campuses/${created.id}`,
    ),
  ).toBe(true)

  await user.click(within(row).getByRole('button', { name: 'Reactivar' }))
  await screen.findByText('Sede reactivada.')
  await waitFor(() => expect(within(row).getByText('Activa')).toBeTruthy())
  const reactivate = backend.calls.filter(
    (call) => call.method === 'PATCH' && call.path === `/api/v1/campuses/${created.id}`,
  )
  expect(reactivate.at(-1)?.body).toEqual({ status: 'active' })
})

it('crea, edita, desactiva y reactiva jornadas locales en la sede activa', async () => {
  const user = userEvent.setup()
  const backend = makeBackend()
  renderPage()

  await screen.findByText('Jornada mañana')
  expect(screen.getByText('06:00 – 12:00')).toBeTruthy()
  await user.click(screen.getByRole('button', { name: /Agregar jornada/ }))
  let dialog = await screen.findByRole('dialog')
  await user.type(within(dialog).getByLabelText('Nombre de la jornada'), 'Jornada tarde')
  fireEvent.change(within(dialog).getByLabelText('Hora de inicio'), {
    target: { value: '18:00' },
  })
  fireEvent.change(within(dialog).getByLabelText('Hora de fin'), {
    target: { value: '12:00' },
  })
  await user.click(within(dialog).getByRole('button', { name: 'Crear jornada' }))
  await within(dialog).findByText('La hora de fin debe ser mayor que la hora de inicio.')
  expect(
    backend.calls.some((call) => call.method === 'POST' && call.path === '/api/v1/shifts'),
  ).toBe(false)

  fireEvent.change(within(dialog).getByLabelText('Hora de fin'), {
    target: { value: '22:00' },
  })
  await user.click(within(dialog).getByRole('button', { name: 'Crear jornada' }))
  await screen.findByText('Jornada creada.')
  await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())

  const createCall = backend.calls.find(
    (call) => call.method === 'POST' && call.path === '/api/v1/shifts',
  )
  expect(createCall?.headers.get('X-CSRF-Token')).toBe(token)
  expect(createCall?.body).toEqual({
    campus_id: northId,
    name: 'Jornada tarde',
    start_time: '18:00:00',
    end_time: '22:00:00',
  })

  const shiftsList = await screen.findByRole('list', { name: 'Jornadas de Sede Norte' })
  let row = within(shiftsList).getByText('Jornada tarde').closest('li')!
  expect(within(row).getByText('18:00 – 22:00')).toBeTruthy()
  const created = backend.state.shifts.find((shift) => shift.name === 'Jornada tarde')!

  await user.click(within(row).getByRole('button', { name: 'Editar' }))
  dialog = await screen.findByRole('dialog')
  const start = within(dialog).getByLabelText<HTMLInputElement>('Hora de inicio')
  expect(start.value).toBe('18:00')
  fireEvent.change(start, { target: { value: '17:30' } })
  await user.click(within(dialog).getByRole('button', { name: 'Guardar cambios' }))
  await screen.findByText('Jornada actualizada.')
  await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
  const updateCall = backend.calls.find(
    (call) => call.method === 'PATCH' && call.path === `/api/v1/shifts/${created.id}`,
  )
  expect(updateCall?.headers.get('X-CSRF-Token')).toBe(token)
  expect(updateCall?.body).toEqual({
    name: 'Jornada tarde',
    start_time: '17:30:00',
    end_time: '22:00:00',
  })

  row = within(shiftsList).getByText('Jornada tarde').closest('li')!
  expect(within(row).getByText('17:30 – 22:00')).toBeTruthy()
  await user.click(within(row).getByRole('button', { name: 'Desactivar' }))
  dialog = await screen.findByRole('dialog')
  expect(within(dialog).getByRole('heading', { name: 'Desactivar jornada' })).toBeTruthy()
  await user.click(within(dialog).getByRole('button', { name: 'Desactivar jornada' }))
  await screen.findByText('Jornada desactivada.')
  await waitFor(() => expect(within(row).getByText('Inactiva')).toBeTruthy())
  expect(screen.queryByRole('dialog')).toBeNull()
  expect(
    backend.calls.some(
      (call) => call.method === 'DELETE' && call.path === `/api/v1/shifts/${created.id}`,
    ),
  ).toBe(true)

  await user.click(within(row).getByRole('button', { name: 'Reactivar' }))
  await screen.findByText('Jornada reactivada.')
  await waitFor(() => expect(within(row).getByText('Activa')).toBeTruthy())
  const reactivate = backend.calls.filter(
    (call) => call.method === 'PATCH' && call.path === `/api/v1/shifts/${created.id}`,
  )
  expect(reactivate.at(-1)?.body).toEqual({ status: 'active' })
})

it('bloquea nuevas jornadas en sedes inactivas y muestra el estado vacío', async () => {
  const user = userEvent.setup()
  makeBackend({ campuses: [{ ...northCampus }, { ...southCampus }] })
  renderPage()

  await screen.findByText('Jornada mañana')
  expect(screen.getByLabelText<HTMLSelectElement>('Sede para jornadas').value).toBe(northId)
  await user.selectOptions(screen.getByLabelText('Sede para jornadas'), southId)
  await screen.findByText(/La sede está inactiva/)
  expect(screen.queryByRole('button', { name: /Agregar jornada/ })).toBeNull()
  await screen.findByText('Esta sede aún no tiene jornadas')

  await user.selectOptions(screen.getByLabelText('Sede para jornadas'), northId)
  await screen.findByRole('button', { name: /Agregar jornada/ })
  await screen.findByText('Jornada mañana')
})

it('conserva diálogos y datos ante duplicados y conflictos de referencia', async () => {
  const user = userEvent.setup()
  const backend = makeBackend()
  backend.setIntercept((call) =>
    call.method === 'POST' && call.path === '/api/v1/campuses'
      ? Response.json({ code: 'DUPLICATE', message: 'detalle interno' }, { status: 409 })
      : undefined,
  )
  renderPage()

  const initialList = await screen.findByRole('list', { name: 'Sedes de la institución' })
  expect(within(initialList).getByText('Sede Norte')).toBeTruthy()
  await user.click(screen.getByRole('button', { name: /Agregar sede/ }))
  const dialog = await screen.findByRole('dialog')
  await user.type(within(dialog).getByLabelText('Nombre de la sede'), 'Sede Norte')
  await user.click(within(dialog).getByRole('button', { name: 'Crear sede' }))
  await within(dialog).findByText(/Ya existe un registro con ese nombre/)
  expect(within(dialog).queryByText('detalle interno')).toBeNull()
  expect(within(dialog).getByLabelText<HTMLInputElement>('Nombre de la sede').value).toBe(
    'Sede Norte',
  )
  await user.click(within(dialog).getByRole('button', { name: 'Cancelar' }))
  await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())

  backend.setIntercept((call) =>
    call.method === 'POST' && call.path === '/api/v1/shifts'
      ? Response.json({ code: 'REFERENCE_CONFLICT' }, { status: 409 })
      : undefined,
  )
  await screen.findByText('Jornada mañana')
  await user.click(screen.getByRole('button', { name: /Agregar jornada/ }))
  const shiftDialog = await screen.findByRole('dialog')
  await user.type(within(shiftDialog).getByLabelText('Nombre de la jornada'), 'Jornada noche')
  fireEvent.change(within(shiftDialog).getByLabelText('Hora de inicio'), {
    target: { value: '19:00' },
  })
  fireEvent.change(within(shiftDialog).getByLabelText('Hora de fin'), {
    target: { value: '23:00' },
  })
  await user.click(within(shiftDialog).getByRole('button', { name: 'Crear jornada' }))
  await within(shiftDialog).findByText(/La sede está inactiva/)
  expect(within(shiftDialog).getByLabelText<HTMLInputElement>('Nombre de la jornada').value).toBe(
    'Jornada noche',
  )
})

it('redirige al login ante una sesión expirada sin consultar la configuración', async () => {
  const backend = makeBackend()
  backend.setIntercept((call) =>
    call.method === 'GET' && call.path === '/api/v1/auth/me'
      ? Response.json({ code: 'AUTH_REQUIRED' }, { status: 401 })
      : undefined,
  )
  renderPage()
  await screen.findByText('Inicio de sesión')
  expect(backend.calls.some((call) => call.path.startsWith('/api/v1/institution'))).toBe(false)
  expect(backend.calls.some((call) => call.path.startsWith('/api/v1/campuses'))).toBe(false)
})

it('deniega la ruta directa sin permiso institucional', async () => {
  const backend = makeBackend({
    session: {
      ...managerSession,
      effective_grants: [{ permission_code: 'institution.read', scope: 'group' }],
    },
  })
  renderPage()
  await screen.findByText(/No tienes permiso para consultar la configuración institucional/)
  expect(backend.calls).toHaveLength(1)
})

it('muestra modo lectura para institution.read sin acciones de escritura', async () => {
  makeBackend({
    session: {
      ...managerSession,
      effective_grants: [{ permission_code: 'institution.read', scope: 'institution' }],
    },
  })
  renderPage()

  const name = await screen.findByLabelText<HTMLInputElement>('Nombre de la institución')
  expect(name.disabled).toBe(true)
  expect(screen.getByLabelText<HTMLInputElement>('Archivo de logo').disabled).toBe(true)
  await screen.findByText('Jornada mañana')
  expect(screen.queryByRole('button', { name: 'Guardar institución' })).toBeNull()
  expect(screen.queryByRole('button', { name: 'Guardar logo' })).toBeNull()
  expect(screen.queryByRole('button', { name: /Agregar sede/ })).toBeNull()
  expect(screen.queryByRole('button', { name: /Agregar jornada/ })).toBeNull()
  expect(screen.queryByRole('button', { name: 'Editar' })).toBeNull()
  expect(screen.queryByRole('button', { name: 'Desactivar' })).toBeNull()
  expect(screen.getByRole('button', { name: 'Jornadas' })).toBeTruthy()
})

it('muestra estado vacío de sedes y recupera un error de carga con reintento', async () => {
  const user = userEvent.setup()
  const backend = makeBackend({ campuses: [], shifts: [] })
  let failCampuses = true
  backend.setIntercept((call) =>
    failCampuses && call.method === 'GET' && call.path === '/api/v1/campuses'
      ? Response.json({ code: 'INTERNAL' }, { status: 500 })
      : undefined,
  )
  renderPage()

  await screen.findByText('Datos institucionales')
  await screen.findByText('El servicio no está disponible. Inténtalo de nuevo más tarde.')
  expect(screen.queryByRole('heading', { name: 'Jornadas' })).toBeNull()
  failCampuses = false
  await user.click(screen.getByRole('button', { name: 'Reintentar' }))
  await screen.findByText('Todavía no hay sedes')
  expect(screen.queryByRole('heading', { name: 'Jornadas' })).toBeNull()
})

it('anuncia la carga inicial mientras consulta sesión y configuración', async () => {
  const backend = makeBackend()
  backend.setIntercept((call) =>
    call.method === 'GET' && call.path === '/api/v1/institution'
      ? Response.json({ code: 'INTERNAL' }, { status: 500 })
      : undefined,
  )
  renderPage()
  expect(screen.getByRole('status').textContent).toContain('Verificando acceso')
  await screen.findByText('No se pudo cargar la configuración institucional')
  expect(screen.queryByLabelText('Nombre de la institución')).toBeNull()
})
