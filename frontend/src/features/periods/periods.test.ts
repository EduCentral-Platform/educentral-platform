import { it, expect, vi } from 'vitest'
import { ApiError } from '../../lib/api/apiClient'
import { transition, conflict } from './periods'
it('mantiene la clave del reintento y exige motivo de reapertura', async () => {
  const send = transition(
    {
      id: 'a',
      name: 'P',
      status: 'closed',
      version: 2,
      start_date: '2026-01-01',
      end_date: '2026-01-31',
    },
    {
      user_id: 'a',
      full_name: 'Demo',
      active_institution_id: null,
      csrf_token: 'x',
      institutions: [],
      effective_grants: [],
    },
  )
  const post = vi.spyOn(globalThis, 'fetch').mockRejectedValue(new Error('sin conexión'))
  try {
    await expect(send('  ')).rejects.toThrow()
    expect(post).not.toHaveBeenCalled()
    for (const reason of ['A', 'A', 'B']) await expect(send(reason)).rejects.toThrow()
    const keys = post.mock.calls.map((call) => new Headers(call[1]?.headers).get('Idempotency-Key'))
    expect(keys[0]).toBeTruthy()
    expect(keys[0]).toBe(keys[1])
    expect(keys[1]).not.toBe(keys[2])
    expect(conflict(new ApiError(409, '', 'PERIOD_INCOMPLETE', { pending_count: 3 }))).toContain(
      '3',
    )
  } finally {
    post.mockRestore()
  }
})
