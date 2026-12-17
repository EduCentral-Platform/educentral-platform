import { afterEach, expect, it, vi } from 'vitest'
import { ApiError } from '../../lib/api/apiClient'
import { assignmentCreateSchema, assignmentPatchSchema } from './assignments.types'
import {
  assignmentActions,
  assignmentErrorText,
  listAssignments,
  requiresLogin,
} from './assignments.api'

const id = '11111111-1111-4111-8111-111111111111'
const token = 'x'.repeat(32)
const assignment = {
  id,
  teacher_membership_id: id,
  group_id: id,
  subject_id: id,
  start_date: '2026-12-01',
  end_date: null,
  status: 'active',
}

afterEach(() => vi.unstubAllGlobals())

it('valida las fechas y requiere al menos los identificadores del contrato', () => {
  const valid = {
    teacher_membership_id: id,
    group_id: id,
    subject_id: id,
    start_date: '2026-12-01',
  }
  expect(assignmentCreateSchema.parse(valid)).toEqual(valid)
  expect(assignmentCreateSchema.safeParse({ ...valid, end_date: '2026-11-30' }).success).toBe(false)
  expect(assignmentCreateSchema.safeParse({ ...valid, group_id: 'wrong' }).success).toBe(false)
  expect(assignmentPatchSchema.safeParse({ end_date: null }).success).toBe(true)
  expect(assignmentPatchSchema.safeParse({ status: 'inactive' }).success).toBe(false)
})

it('envía filtros y respeta el esquema paginado de asignaciones', async () => {
  const page = { items: [assignment], limit: 50, offset: 0, total: 1 }
  const fetchMock = vi.fn().mockResolvedValue(Response.json(page))
  vi.stubGlobal('fetch', fetchMock)
  await expect(
    listAssignments(
      { offset: 0, group_id: id, subject_id: id, at: '2026-12-15' },
      new AbortController().signal,
    ),
  ).resolves.toEqual(page)
  expect(fetchMock.mock.calls[0]?.[0]).toBe(
    `/api/v1/assignments?limit=50&offset=0&group_id=${id}&subject_id=${id}&at=2026-12-15`,
  )
})

it('usa el contrato CRUD, cookies y CSRF para gestionar asignaciones', async () => {
  const fetchMock = vi
    .fn<typeof fetch>()
    .mockResolvedValueOnce(Response.json(assignment, { status: 201 }))
    .mockResolvedValueOnce(Response.json({ ...assignment, end_date: '2026-12-20' }))
    .mockResolvedValueOnce(new Response(null, { status: 204 }))
  vi.stubGlobal('fetch', fetchMock)
  const actions = assignmentActions(token)
  await actions.create({
    teacher_membership_id: id,
    group_id: id,
    subject_id: id,
    start_date: '2026-12-01',
  })
  await actions.updateEndDate(id, { end_date: '2026-12-20' })
  await actions.deactivate(id)
  expect(fetchMock.mock.calls.map(([, init]) => init?.method)).toEqual(['POST', 'PATCH', 'DELETE'])
  for (const [, init] of fetchMock.mock.calls) {
    expect(init?.credentials).toBe('include')
    expect(new Headers(init?.headers).get('X-CSRF-Token')).toBe(token)
  }
})

it('presenta errores de permisos e IDs ajenos sin exponer detalles internos', () => {
  expect(requiresLogin(new ApiError(401, ''))).toBe(true)
  expect(assignmentErrorText(new ApiError(403, 'secreto'))).toContain('permiso')
  expect(assignmentErrorText(new ApiError(404, 'secreto'))).toContain('no está disponible')
  expect(assignmentErrorText(new ApiError(409, 'secreto'))).toContain('conflicto')
  expect(assignmentErrorText(new ApiError(403, 'secreto'))).not.toContain('secreto')
})
