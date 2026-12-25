import { afterEach, expect, it, vi } from 'vitest'

import { ApiError } from '../../lib/api/apiClient'
import { accessFor, type Session } from '../users/users.types'
import {
  logoErrorText,
  organizationActions,
  organizationErrorText,
  organizationKeys,
  requiresLogin,
} from './organization.api'
import {
  MAX_LOGO_BYTES,
  campusFormSchema,
  campusInput,
  fromApiTime,
  institutionFormSchema,
  institutionFormValues,
  institutionUpdate,
  isValidTimeZone,
  logoFormSchema,
  shiftFormSchema,
  shiftRange,
  toApiTime,
  type Institution,
} from './organization.types'

const id = '11111111-1111-4111-8111-111111111111'
const campusId = '22222222-2222-4222-8222-222222222222'
const shiftId = '33333333-3333-4333-8333-333333333333'
const token = 'x'.repeat(32)

afterEach(() => vi.unstubAllGlobals())

const institution: Institution = {
  id,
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

const session: Session = {
  user_id: id,
  full_name: 'Rectora Ana',
  active_institution_id: id,
  institutions: [{ id, name: 'Colegio San Rafael' }],
  effective_grants: [],
  csrf_token: token,
}

it('expone permisos institucionales de lectura y gestión con alcance institucional', () => {
  expect(
    accessFor({
      ...session,
      effective_grants: [{ permission_code: 'institution.read', scope: 'institution' }],
    }),
  ).toMatchObject({ institutionRead: true, institutionManage: false })
  expect(
    accessFor({
      ...session,
      effective_grants: [{ permission_code: 'institution.manage', scope: 'institution' }],
    }),
  ).toMatchObject({ institutionRead: true, institutionManage: true })
  expect(
    accessFor({
      ...session,
      effective_grants: [{ permission_code: 'institution.manage', scope: 'own' }],
    }),
  ).toMatchObject({ institutionRead: false, institutionManage: false })
  expect(
    accessFor({
      ...session,
      effective_grants: [{ permission_code: 'institution.manage', scope: 'institution' }],
      active_institution_id: null,
    }).institutionManage,
  ).toBe(false)
})

it('valida y normaliza los datos institucionales según el contrato', () => {
  const parsed = institutionFormSchema.parse({
    name: '  Colegio San Rafael  ',
    legal_name: '  Fundación San Rafael ',
    nit: ' 900123456-7 ',
    timezone: ' America/Bogota ',
    primary_color: ' #090e3f ',
  })
  expect(parsed).toEqual({
    name: 'Colegio San Rafael',
    legal_name: 'Fundación San Rafael',
    nit: '900123456-7',
    timezone: 'America/Bogota',
    primary_color: '#090e3f',
  })
  expect(institutionUpdate(parsed, 3)).toEqual({
    name: 'Colegio San Rafael',
    legal_name: 'Fundación San Rafael',
    nit: '900123456-7',
    timezone: 'America/Bogota',
    primary_color: '#090e3f',
    expected_version: 3,
  })
  expect(
    institutionUpdate(
      { name: 'Colegio', legal_name: '', nit: '', timezone: 'UTC', primary_color: '' },
      7,
    ),
  ).toEqual({
    name: 'Colegio',
    legal_name: null,
    nit: null,
    timezone: 'UTC',
    primary_color: null,
    expected_version: 7,
  })
  expect(institutionFormValues(institution)).toEqual({
    name: 'Colegio San Rafael',
    legal_name: 'Fundación San Rafael',
    nit: '900123456-7',
    timezone: 'America/Bogota',
    primary_color: '#090E3F',
  })
})

it('rechaza nombre vacío, zona horaria inválida y color fuera de formato', () => {
  expect(isValidTimeZone('America/Bogota')).toBe(true)
  expect(isValidTimeZone('Marte/Olimpo')).toBe(false)
  expect(isValidTimeZone('')).toBe(false)
  for (const bad of [
    { name: '   ' },
    { name: 'x'.repeat(161) },
    { legal_name: 'x'.repeat(161) },
    { nit: 'x'.repeat(21) },
    { timezone: 'Marte/Olimpo' },
    { primary_color: '#FFF' },
    { primary_color: 'rojo' },
  ]) {
    const result = institutionFormSchema.safeParse({
      name: 'Colegio',
      legal_name: '',
      nit: '',
      timezone: 'UTC',
      primary_color: '',
      ...bad,
    })
    expect(result.success).toBe(false)
  }
})

it('valida logo PNG/JPEG hasta 2 MiB y rechaza SVG, vacíos y archivos grandes', () => {
  const png = new File([new Uint8Array(8)], 'logo.png', { type: 'image/png' })
  const jpeg = new File([new Uint8Array(8)], 'logo.jpg', { type: 'image/jpeg' })
  expect(logoFormSchema.parse({ file: png })).toEqual({ file: png })
  expect(logoFormSchema.parse({ file: jpeg })).toEqual({ file: jpeg })
  for (const bad of [
    undefined,
    new File([''], 'vacio.png', { type: 'image/png' }),
    new File(['<svg/>'], 'logo.svg', { type: 'image/svg+xml' }),
    new File([new Uint8Array(MAX_LOGO_BYTES + 1)], 'grande.png', { type: 'image/png' }),
  ]) {
    expect(logoFormSchema.safeParse({ file: bad }).success).toBe(false)
  }
})

it('valida y normaliza sedes', () => {
  expect(campusFormSchema.parse({ name: '  Sede Norte ', address: ' Calle 10 ' })).toEqual({
    name: 'Sede Norte',
    address: 'Calle 10',
  })
  expect(campusInput({ name: 'Sede Norte', address: '' })).toEqual({
    name: 'Sede Norte',
    address: null,
  })
  expect(campusFormSchema.safeParse({ name: ' ', address: '' }).success).toBe(false)
  expect(campusFormSchema.safeParse({ name: 'x'.repeat(121), address: '' }).success).toBe(false)
  expect(campusFormSchema.safeParse({ name: 'Sede', address: 'x'.repeat(251) }).success).toBe(false)
})

it('valida jornadas locales HH:mm con hora de fin mayor a la de inicio', () => {
  expect(
    shiftFormSchema.parse({ name: ' Mañana ', start_time: '06:00', end_time: '12:00' }),
  ).toEqual({
    name: 'Mañana',
    start_time: '06:00',
    end_time: '12:00',
  })
  for (const bad of [
    { name: ' ', start_time: '06:00', end_time: '12:00' },
    { name: 'Mañana', start_time: '', end_time: '12:00' },
    { name: 'Mañana', start_time: '6:00', end_time: '12:00' },
    { name: 'Mañana', start_time: '12:00', end_time: '12:00' },
    { name: 'Mañana', start_time: '13:00', end_time: '12:00' },
    { name: 'Mañana', start_time: '06:00:00', end_time: '12:00' },
  ]) {
    expect(shiftFormSchema.safeParse(bad).success).toBe(false)
  }
  const inverted = shiftFormSchema.safeParse({
    name: 'Tarde',
    start_time: '18:00',
    end_time: '12:00',
  })
  expect(inverted.error?.issues[0].path).toEqual(['end_time'])
  expect(toApiTime('06:30')).toBe('06:30:00')
  expect(toApiTime('06:30:15')).toBe('06:30:15')
  expect(fromApiTime('06:30:00')).toBe('06:30')
  expect(shiftRange({ start_time: '06:00:00', end_time: '12:00:00' })).toBe('06:00 – 12:00')
})

it('traduce errores del contrato sin filtrar mensajes internos', () => {
  expect(requiresLogin(new ApiError(401, ''))).toBe(true)
  expect(requiresLogin(new ApiError(403, ''))).toBe(false)
  expect(requiresLogin(null)).toBe(false)
  expect(organizationErrorText(new TypeError('sin red'))).toContain('conexión')
  expect(organizationErrorText(new ApiError(403, 'interno', 'CSRF_INVALID'))).toContain(
    'sesión cambió',
  )
  expect(organizationErrorText(new ApiError(409, 'interno', 'VERSION_CONFLICT'))).toContain(
    'modificada por otro usuario',
  )
  expect(organizationErrorText(new ApiError(409, 'interno', 'DUPLICATE'))).toContain(
    'Ya existe un registro',
  )
  expect(organizationErrorText(new ApiError(409, 'interno', 'REFERENCE_CONFLICT'))).toContain(
    'sede está inactiva',
  )
  expect(organizationErrorText(new ApiError(401, 'interno'))).toContain('Inicia sesión')
  expect(organizationErrorText(new ApiError(403, 'interno'))).toContain('permiso')
  expect(organizationErrorText(new ApiError(404, 'interno'))).toContain('ya no está disponible')
  expect(organizationErrorText(new ApiError(422, 'interno'))).toContain('Revisa los campos')
  expect(organizationErrorText(new ApiError(429, 'interno'))).toContain('Demasiados intentos')
  const generic = organizationErrorText(new ApiError(500, 'detalle interno'))
  expect(generic).toContain('no está disponible')
  expect(generic).not.toContain('detalle interno')
  expect(logoErrorText(new ApiError(422, 'interno'))).toContain('PNG o JPEG')
  expect(logoErrorText(new ApiError(500, 'interno'))).toBe(generic)
})

it('usa rutas, métodos, CSRF y cuerpos del contrato de organización', async () => {
  const fetchMock = vi.fn<typeof fetch>().mockImplementation((input, init) => {
    const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
    if (init?.method === 'DELETE') return Promise.resolve(new Response(null, { status: 204 }))
    if (url.startsWith('/api/v1/campuses') && !url.includes('?')) {
      return Promise.resolve(
        Response.json({
          id: campusId,
          name: 'Sede Norte',
          address: null,
          status: 'active',
        }),
      )
    }
    if (url.startsWith('/api/v1/shifts')) {
      return Promise.resolve(
        Response.json({
          id: shiftId,
          campus_id: campusId,
          name: 'Mañana',
          start_time: '06:00:00',
          end_time: '12:00:00',
          status: 'active',
        }),
      )
    }
    return Promise.resolve(Response.json(institution))
  })
  vi.stubGlobal('fetch', fetchMock)
  const actions = organizationActions(token)
  await actions.updateInstitution(institutionUpdate(institutionFormValues(institution), 3))
  const logo = new File([new Uint8Array(4)], 'logo.png', { type: 'image/png' })
  await actions.uploadLogo(logo, 4)
  await actions.createCampus({ name: 'Sede Norte', address: null })
  await actions.updateCampus(campusId, { name: 'Sede Norte', address: null })
  await actions.setCampusStatus(campusId, 'inactive')
  await actions.createShift(campusId, { name: 'Mañana', start_time: '06:00', end_time: '12:00' })
  await actions.updateShift(shiftId, { name: 'Mañana', start_time: '07:00', end_time: '13:00' })
  await actions.setShiftStatus(shiftId, 'inactive')

  const calls = fetchMock.mock.calls.map(([url, init]) => [
    url,
    init?.method,
    init?.body,
    new Headers(init?.headers).get('X-CSRF-Token'),
    init?.credentials,
  ])
  expect(calls).toEqual([
    [
      '/api/v1/institution',
      'PATCH',
      JSON.stringify({
        name: institution.name,
        legal_name: institution.legal_name,
        nit: institution.nit,
        timezone: institution.timezone,
        primary_color: institution.primary_color,
        expected_version: 3,
      }),
      token,
      'include',
    ],
    ['/api/v1/institution/logo', 'POST', expect.any(FormData), token, 'include'],
    [
      '/api/v1/campuses',
      'POST',
      JSON.stringify({ name: 'Sede Norte', address: null }),
      token,
      'include',
    ],
    [
      `/api/v1/campuses/${campusId}`,
      'PATCH',
      JSON.stringify({ name: 'Sede Norte', address: null }),
      token,
      'include',
    ],
    [`/api/v1/campuses/${campusId}`, 'DELETE', undefined, token, 'include'],
    [
      '/api/v1/shifts',
      'POST',
      JSON.stringify({
        campus_id: campusId,
        name: 'Mañana',
        start_time: '06:00:00',
        end_time: '12:00:00',
      }),
      token,
      'include',
    ],
    [
      `/api/v1/shifts/${shiftId}`,
      'PATCH',
      JSON.stringify({ name: 'Mañana', start_time: '07:00:00', end_time: '13:00:00' }),
      token,
      'include',
    ],
    [`/api/v1/shifts/${shiftId}`, 'DELETE', undefined, token, 'include'],
  ])
  const logoBody = calls[1][2] as FormData
  expect(logoBody.get('expected_version')).toBe('4')
  expect((logoBody.get('file') as File).name).toBe('logo.png')

  await actions.setCampusStatus(campusId, 'active')
  await actions.setShiftStatus(shiftId, 'active')
  const lastCalls = fetchMock.mock.calls.slice(-2)
  expect(lastCalls[0][0]).toBe(`/api/v1/campuses/${campusId}`)
  expect(lastCalls[0][1]?.method).toBe('PATCH')
  expect(lastCalls[0][1]?.body).toBe(JSON.stringify({ status: 'active' }))
  expect(lastCalls[1][0]).toBe(`/api/v1/shifts/${shiftId}`)
  expect(lastCalls[1][1]?.method).toBe('PATCH')
  expect(lastCalls[1][1]?.body).toBe(JSON.stringify({ status: 'active' }))
})

it('consulta listados paginados y separa la caché por usuario e institución', async () => {
  const fetchMock = vi.fn<typeof fetch>().mockImplementation((input) => {
    const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
    if (url.startsWith('/api/v1/campuses')) {
      return Promise.resolve(Response.json({ items: [], limit: 100, offset: 0, total: 0 }))
    }
    return Promise.resolve(
      Response.json({
        items: [
          {
            id: shiftId,
            campus_id: campusId,
            name: 'Mañana',
            start_time: '06:00:00',
            end_time: '12:00:00',
            status: 'active',
          },
        ],
        limit: 100,
        offset: 0,
        total: 1,
      }),
    )
  })
  vi.stubGlobal('fetch', fetchMock)
  const { listCampuses, listShifts } = await import('./organization.api')
  const signal = new AbortController().signal
  await expect(listCampuses(signal)).resolves.toMatchObject({ total: 0 })
  await expect(listShifts(campusId, signal)).resolves.toMatchObject({ total: 1 })
  const shiftInput = fetchMock.mock.calls[1][0]
  if (typeof shiftInput !== 'string') throw new Error('Se esperaba una URL de texto.')
  const shiftUrl = new URL(shiftInput, 'http://localhost')
  expect(shiftUrl.pathname).toBe('/api/v1/shifts')
  expect(Object.fromEntries(shiftUrl.searchParams)).toEqual({
    campus_id: campusId,
    limit: '100',
    offset: '0',
  })
  expect(organizationKeys('u1', 'i1').institution).not.toEqual(
    organizationKeys('u2', 'i1').institution,
  )
})
