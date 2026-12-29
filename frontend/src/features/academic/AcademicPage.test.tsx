// @vitest-environment jsdom
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router'
import { afterEach, expect, it, vi } from 'vitest'
import { AcademicPage } from './AcademicPage'
import { formSchema } from './academic.types'
import { ApiError } from '../../lib/api/apiClient'
import { message, save } from './academic.api'

const id = '11111111-1111-4111-8111-111111111111'
const other = '22222222-2222-4222-8222-222222222222'
const token = 'x'.repeat(32)
const grade = { id, name: 'Séptimo', order_index: 7, status: 'active' }
const year = {
  id,
  year: 2026,
  start_date: '2026-01-01',
  end_date: '2026-12-31',
  status: 'active',
}
const period = {
  id: other,
  name: 'Primer periodo',
  academic_year_id: id,
  start_date: '2026-01-15',
  end_date: '2026-04-30',
  weight_percent: '40.00',
  status: 'planned',
  version: 2,
}
afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})
function setup({
  manage = true,
  periods = [period],
}: { manage?: boolean; periods?: unknown[] } = {}) {
  const groups: unknown[] = []
  const requests: { path: string; init: RequestInit }[] = []
  const request = vi.fn((url: string, init: RequestInit) => {
    const path = new URL(url, 'http://localhost').pathname
    requests.push({ path, init })
    const kind = path.split('/')[3] ?? ''
    if (path === '/api/v1/auth/me')
      return Response.json({
        user_id: id,
        full_name: 'Demo',
        active_institution_id: id,
        institutions: [{ id, name: 'Demo' }],
        csrf_token: token,
        effective_grants: (manage
          ? ['catalog.read', 'catalog.manage', 'period.manage']
          : ['catalog.read']
        ).map((permission_code) => ({ permission_code, scope: 'institution' })),
      })
    if (path.endsWith('/open') && init.method === 'POST') {
      return Response.json({ ...period, status: 'open', version: 3 })
    }
    if (init.method === 'DELETE') return Response.json({ code: 'CONFLICT' }, { status: 409 })
    if (init.method === 'POST') {
      const group = { id, status: 'active', ...(JSON.parse(init.body as string) as object) }
      groups.push(group)
      return Response.json(group, { status: 201 })
    }
    if (init.method === 'PATCH' || init.method === 'PUT') {
      return Response.json({ ...period, ...(JSON.parse(init.body as string) as object) })
    }
    const data: Record<string, unknown[]> = {
      'academic-years': [year],
      'grade-levels': [grade],
      groups,
      periods,
      campuses: [
        { ...grade, name: 'Norte' },
        { ...grade, id: other, name: 'Sur' },
      ],
      shifts: [{ ...grade, name: 'Mañana', campus_id: id }],
      subjects: [],
    }
    const items = data[kind] ?? []
    return Response.json({ items, total: items.length, offset: 0, limit: 50 })
  })
  vi.stubGlobal('fetch', request)
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <AcademicPage />
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return { user: userEvent.setup(), request, requests }
}
it('filtra jornadas por sede, valida y refresca grupos tras guardar', async () => {
  const { user, request } = setup()
  await screen.findByText('2026')
  await user.click(screen.getByRole('button', { name: 'Grupos' }))
  await user.click(await screen.findByText('+ Crear'))
  await user.click(screen.getByRole('button', { name: 'Guardar' }))
  await screen.findByText('Escribe un nombre.')
  await user.type(screen.getByLabelText('Nombre'), '7A')
  await user.selectOptions(screen.getByLabelText('Sede'), id)
  await user.selectOptions(screen.getByLabelText('Jornada'), await screen.findByText('Mañana'))
  await user.selectOptions(screen.getByLabelText('Sede'), other)
  await screen.findByText('Sin opciones')
  expect(screen.getByLabelText<HTMLSelectElement>('Jornada').value).toBe('')
  await user.selectOptions(screen.getByLabelText('Sede'), id)
  await user.selectOptions(screen.getByLabelText('Jornada'), await screen.findByText('Mañana'))
  await user.selectOptions(screen.getByLabelText('Año académico'), id)
  await user.selectOptions(screen.getByLabelText('Grado'), id)
  await user.click(screen.getByRole('button', { name: 'Guardar' }))
  await screen.findByText('7A')
  const posts = request.mock.calls.filter(([, init]) => init.method === 'POST')
  expect(posts).toHaveLength(1)
  const init = posts[0][1]
  expect(new Headers(init.headers).get('X-CSRF-Token')).toBe(token)
  expect(JSON.parse(init.body as string)).toEqual({
    name: '7A',
    academic_year_id: id,
    grade_level_id: id,
    shift_id: id,
  })
  expect(request.mock.calls.some(([url]) => String(url).includes('/assignment-catalog'))).toBe(
    false,
  )
})
it('conserva el registro ante conflicto', async () => {
  const { user } = setup()
  await user.click(await screen.findByRole('button', { name: 'Grados' }))
  await user.click(await screen.findByText('Desactivar'))
  await user.click(screen.getByText('Confirmar'))
  await screen.findByText(/Conflicto/)
  await user.click(screen.getByText('Cancelar'))
  await screen.findByText('Séptimo')
})
it('respeta solo lectura y muestra el estado vacío', async () => {
  const { user } = setup({ manage: false })
  await screen.findByText('2026')
  expect(screen.queryByText('Editar')).toBeNull()
  await user.click(screen.getByRole('button', { name: 'Materias' }))
  await screen.findByText('Sin registros.')
  expect(screen.queryByText('+ Crear')).toBeNull()
})
it('crea y edita años académicos con fechas válidas', async () => {
  const { user } = setup()
  await user.click(await screen.findByText('+ Crear'))
  await user.type(screen.getByLabelText('Año'), '2027')
  await user.type(screen.getByLabelText('Inicio'), '2027-12-31')
  await user.type(screen.getByLabelText('Fin'), '2027-01-01')
  await user.click(screen.getByRole('button', { name: 'Guardar' }))
  await screen.findByText('El fin debe ser igual o posterior al inicio.')
  await user.clear(screen.getByLabelText('Fin'))
  await user.type(screen.getByLabelText('Fin'), '2027-12-31')
  await user.click(screen.getByRole('button', { name: 'Guardar' }))
  await screen.findByText('Cambios guardados.')
})
it('valida fechas, pesos y versión del periodo', async () => {
  const draft = {
    name: 'P1',
    academic_year_id: id,
    start_date: '2026-02-01',
    end_date: '2026-03-31',
    weight_percent: '50.00',
  }
  const schema = formSchema('periods', false)
  expect(schema.safeParse(draft).success).toBe(true)
  expect(schema.safeParse({ ...draft, end_date: '2026-01-01' }).success).toBe(false)
  expect(schema.safeParse({ ...draft, weight_percent: '101' }).success).toBe(false)
  const row = { ...draft, id, status: 'planned' as const, version: 2 }
  const request = vi.fn<(url: string, init: RequestInit) => Response>(() => Response.json(row))
  vi.stubGlobal('fetch', request)
  await save('periods', token, row, { name: 'Primero' })
  expect(JSON.parse(request.mock.calls[0][1].body as string)).toEqual({
    name: 'Primero',
    expected_version: 2,
  })
})
it('abre un periodo planificado y explica la suma de pesos', async () => {
  const { user, requests } = setup()
  await user.click(await screen.findByRole('button', { name: 'Periodos' }))
  await user.click(await screen.findByText('Abrir'))
  screen.getByText(/sumen 100 %/)
  await user.click(screen.getByText('Confirmar apertura'))
  await screen.findByText('Periodo abierto.')
  const open = requests.find(({ path }) => path.endsWith('/open'))
  expect(open).toBeTruthy()
  expect(JSON.parse(open?.init.body as string)).toEqual({ expected_version: 2 })
  expect(message(new ApiError(422, 'x', 'INVALID_WEIGHT_SUM'))).toBe(
    'Los pesos de los periodos vigentes deben sumar 100 %.',
  )
  expect(message(new ApiError(409, 'x', 'VERSION_CONFLICT'))).toBe(
    'Otro usuario modificó el registro. Recarga e intenta de nuevo.',
  )
})
