import { it, expect, vi } from 'vitest'
import { issue, type Result } from './batch'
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
  const progress = vi.fn<(rows: Result[]) => void>()
  try {
    await expect(
      issue(['a', 'a', 'b', 'c', 'd'], 'r', {}, new AbortController().signal, progress),
    ).rejects.toMatchObject({ status: 403 })
    expect(request).toHaveBeenCalledTimes(3)
    const items = progress.mock.calls.at(-1)?.[0]
    expect(items?.map((item) => item.member)).toEqual(['a', 'b', 'c'])
    expect(items?.[0].pdf).toBeTruthy()
    expect(items?.[1].error).toContain('Conflicto')
    expect(items?.[2].error).toContain('permiso')
  } finally {
    request.mockRestore()
  }
})
