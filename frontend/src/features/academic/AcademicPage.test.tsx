// @vitest-environment jsdom
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router'
import { afterEach, expect, it, vi } from 'vitest'
import { AcademicPage } from './AcademicPage'
import { formSchema } from './academic.types'
import { save } from './academic.api'

const id = '11111111-1111-4111-8111-111111111111'
const other = '22222222-2222-4222-8222-222222222222'
const token = 'x'.repeat(32)
const grade = { id, name: 'Séptimo', order_index: 7, status: 'active' }
afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})
function setup(manage = true) {
  const groups: unknown[] = []
  const request = vi.fn((url: string, init: RequestInit) => {
    const path = new URL(url, 'http://localhost')
    const kind = path.pathname.split('/').pop() ?? ''
    if (kind === 'me')
      return Response.json({
        user_id: id,
        full_name: 'Demo',
        active_institution_id: id,
        institutions: [{ id, name: 'Demo' }],
        csrf_token: token,
        effective_grants: (manage ? ['catalog.read', 'catalog.manage'] : ['catalog.read']).map(
          (permission_code) => ({ permission_code, scope: 'institution' }),
        ),
      })
    if (init.method === 'DELETE') return Response.json({ code: 'CONFLICT' }, { status: 409 })
    if (init.method === 'POST') {
      const group = { id, status: 'active', ...(JSON.parse(init.body as string) as object) }
      groups.push(group)
      return Response.json(group, { status: 201 })
    }
    const data: Record<string, unknown[]> = {
      'grade-levels': [grade],
      groups,
      campuses: [
        { ...grade, name: 'Norte' },
        { ...grade, id: other, name: 'Sur' },
      ],
      shifts: [{ ...grade, name: 'Mañana', campus_id: id }],
      'academic-years': [{ ...grade, year: 2026 }],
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
  return { user: userEvent.setup(), request }
}
it('filtra jornadas por sede, valida y refresca grupos tras guardar', async () => {
  const { user, request } = setup()
  await user.click(await screen.findByText('Grupos'))
  await user.click(await screen.findByText('+ Crear'))
  await user.click(screen.getByText('Guardar'))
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
  await user.click(screen.getByText('Guardar'))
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
})
it('conserva el registro ante conflicto', async () => {
  const { user } = setup()
  await user.click(await screen.findByText('Desactivar'))
  await user.click(screen.getByText('Confirmar'))
  await screen.findByText(/Conflicto/)
  await user.click(screen.getByText('Cancelar'))
  await screen.findByText('Séptimo')
})
it('respeta solo lectura y muestra el estado vacío', async () => {
  const { user } = setup(false)
  await screen.findByText('Séptimo')
  expect(screen.queryByText('Editar')).toBeNull()
  await user.click(screen.getByText('Materias'))
  await screen.findByText('Sin registros.')
  expect(screen.queryByText('+ Crear')).toBeNull()
})
it('valida fechas, pesos y versión del periodo', async () => {
  const period = {
    name: 'P1',
    academic_year_id: id,
    start_date: '2026-02-01',
    end_date: '2026-03-31',
    weight_percent: '50.00',
  }
  const schema = formSchema('periods', false)
  expect(schema.safeParse(period).success).toBe(true)
  expect(schema.safeParse({ ...period, end_date: '2026-01-01' }).success).toBe(false)
  expect(schema.safeParse({ ...period, weight_percent: '101' }).success).toBe(false)
  const row = { ...period, id, status: 'planned' as const, version: 2 }
  const request = vi.fn<(url: string, init: RequestInit) => Response>(() => Response.json(row))
  vi.stubGlobal('fetch', request)
  await save('periods', token, row, { name: 'Primero' })
  expect(JSON.parse(request.mock.calls[0][1].body as string)).toEqual({
    name: 'Primero',
    expected_version: 2,
  })
})
