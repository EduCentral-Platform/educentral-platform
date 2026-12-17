import { afterEach, it, expect, vi } from 'vitest'
import { ApiError } from '../../lib/api/apiClient'
import { readAttendance, submit, history, errorText } from './attendance.api'
import { canConfirm, correction, permissions, summarize, type Attendance } from './attendance.types'
const id = crypto.randomUUID()
const signal = new AbortController().signal
const row = {
  enrollment_id: crypto.randomUUID(),
  student_name: 'Camila',
  status: 'present' as const,
  note: null,
}
const data: Attendance = {
  session_id: id,
  items: [row],
  status: 'scheduled',
  version: 1,
  limit: 100,
  total: 1,
  offset: 0,
}
afterEach(() => vi.unstubAllGlobals())
it('CP08 rechaza listas vacías, incompletas, canceladas y confirmadas', async () => {
  const pending = { ...row, status: null }
  expect(summarize([pending, row])).toEqual({
    pending: 1,
    present: 1,
    late: 0,
    absent: 0,
    justified: 0,
  })
  expect(canConfirm({ ...data, items: [], total: 0 })).toBe(false)
  expect(canConfirm({ ...data, total: 2 })).toBe(false)
  expect(canConfirm({ ...data, status: 'cancelled' })).toBe(false)
  expect(canConfirm({ ...data, status: 'completed' })).toBe(false)
  await expect(submit({ ...data, items: [pending] }, 'token', 'key')).rejects.toThrow()
})
it('combina todas las páginas antes de permitir confirmar', async () => {
  const items = Array.from({ length: 100 }, () => ({ ...row, enrollment_id: crypto.randomUUID() }))
  const fetch = vi
    .fn()
    .mockResolvedValueOnce(Response.json({ ...data, total: 101, items }))
    .mockResolvedValueOnce(Response.json({ ...data, total: 101, offset: 100 }))
  vi.stubGlobal('fetch', fetch)
  const result = await readAttendance(id, signal)
  expect(result.items).toHaveLength(101)
  expect(canConfirm(result)).toBe(true)
  expect(fetch.mock.calls[1][0]).toContain('offset=100')
})
it.each([{ version: 2 }, { offset: 0 }, { items: [] }, { items: [row] }])(
  'rechaza páginas inconsistentes %o',
  async (patch) => {
    vi.stubGlobal(
      'fetch',
      vi
        .fn()
        .mockResolvedValueOnce(Response.json({ ...data, total: 2 }))
        .mockResolvedValueOnce(
          Response.json({
            ...data,
            items: [{ ...row, enrollment_id: crypto.randomUUID() }],
            offset: 1,
            total: 2,
            ...patch,
          }),
        ),
    )
    await expect(readAttendance(id, signal)).rejects.toThrow()
  },
)
it('CP09 y CP10 envían versión, CSRF y clave estable ante un reintento', async () => {
  const response = {
    session_id: id,
    status: 'completed',
    version: 2,
    confirmed_at: '2026-12-14T12:00:00Z',
    affected_count: 1,
  }
  const fetch = vi
    .fn<typeof globalThis.fetch>()
    .mockRejectedValueOnce(new TypeError())
    .mockResolvedValueOnce(Response.json(response))
    .mockResolvedValueOnce(Response.json({ ...response, version: 3 }))
  vi.stubGlobal('fetch', fetch)
  await expect(submit(data, 'token', 'key')).rejects.toThrow()
  await submit(data, 'token', 'key')
  const change = correction(row, 'late', '  Error de registro ')
  await submit({ ...data, version: 2, status: 'completed' }, 'token', 'next', change)
  expect(fetch.mock.calls.map(([url]) => url)).toEqual(
    ['confirm', 'confirm', 'corrections'].map(
      (path) => '/api/v1/class-sessions/' + id + '/' + path,
    ),
  )
  for (const [i, [, init]] of fetch.mock.calls.entries()) {
    expect(init?.method).toBe('POST')
    expect(new Headers(init?.headers).get('X-CSRF-Token')).toBe('token')
    expect(new Headers(init?.headers).get('Idempotency-Key')).toBe(i === 2 ? 'next' : 'key')
    expect(JSON.parse(typeof init?.body === 'string' ? init.body : '{}')).toEqual(
      i === 2
        ? {
            expected_version: 2,
            reason: 'Error de registro',
            records: [{ enrollment_id: row.enrollment_id, status: 'late', note: null }],
          }
        : { expected_version: 1 },
    )
  }
})
it('valida cambio de estado y motivo', () => {
  for (const reason of ['', '  ', 'a'.repeat(501)])
    expect(() => correction(row, 'late', reason)).toThrow()
  expect(() => correction(row, 'present', 'motivo')).toThrow()
  expect(() => correction(row, 'invalid', 'motivo')).toThrow()
  expect(correction(row, 'absent', 'a'.repeat(500)).reason).toHaveLength(500)
})
it('no deduce corrección ni auditoría del permiso para confirmar', () => {
  const profile = {
    user_id: id,
    active_institution_id: id,
    full_name: 'Ana',
    institutions: [{ id, name: 'Escuela' }],
    csrf_token: 'token',
    effective_grants: ['attendance.read', 'attendance.confirm'].map((permission_code) => ({
      permission_code,
      scope: 'assignment',
    })),
  }
  expect(permissions(profile)).toMatchObject({
    read: true,
    confirm: true,
    correct: false,
    audit: false,
  })
  expect(permissions({ ...profile, active_institution_id: null }).read).toBe(false)
})
it('excluye historiales de otras sesiones', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue(
      Response.json({
        total: 1,
        limit: 100,
        offset: 0,
        items: [
          {
            id,
            actor_user_id: null,
            action: 'attendance.correct',
            entity_id: crypto.randomUUID(),
            created_at: '2026-12-14T12:00:00Z',
            result: 'success',
          },
        ],
      }),
    ),
  )
  await expect(history(id, signal)).rejects.toThrow()
})
it('informa conflictos sin mostrar mensajes internos', () => {
  expect(errorText(new ApiError(409, 'privado'))).toContain('sesión cambió')
  for (const code of [401, 403, 404, 422, 500])
    expect(errorText(new ApiError(code, 'privado'))).not.toContain('privado')
})
