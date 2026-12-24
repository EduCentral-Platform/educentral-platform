import { it, expect, vi } from 'vitest'
import { issue } from './batch'
it('evita duplicados, informa fallos parciales y detiene el lote al perder autorización', async () => {
  const request = vi
    .spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(
      Response.json({
        id: '11111111-1111-4111-8111-111111111111',
        revision_id: 'r',
        enrollment_id: 'a',
      }),
    )
    .mockResolvedValueOnce(new Response(null, { status: 409 }))
    .mockResolvedValueOnce(new Response(null, { status: 403 }))
  const progress = vi.fn()
  try {
    await expect(
      issue(['a', 'a', 'b', 'c', 'd'], 'r', {}, new AbortController().signal, progress),
    ).rejects.toMatchObject({ status: 403 })
    expect(request).toHaveBeenCalledTimes(3)
    expect(progress).toHaveBeenLastCalledWith([
      expect.objectContaining({ member: 'a', pdf: expect.any(String) }),
      expect.objectContaining({ member: 'b', error: expect.any(String) }),
      expect.objectContaining({ member: 'c', error: expect.any(String) }),
    ])
  } finally {
    request.mockRestore()
  }
})
