import { expect, it, vi } from 'vitest'
import { filters, download } from './reports'
it('excluye filtros vacíos y campos ajenos al contrato', () => {
  const id = '11111111-1111-4111-8111-111111111111'
  expect(filters({ group_id: id, shift_id: '', offset: '50', institution_id: id })).toEqual({
    group_id: id,
  })
  expect(() => filters({ group_id: 'no' })).toThrow()
})
it('rechaza descargas denegadas o con formato inesperado', async () => {
  const request = vi
    .spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(new Response(null, { status: 403 }))
    .mockResolvedValueOnce(new Response('html'))
  try {
    const run = () =>
      download('/reports/academic/export', 'text/csv', 'informe.csv', new AbortController().signal)
    await expect(run()).rejects.toMatchObject({ status: 403 })
    await expect(run()).rejects.toThrow('Formato')
  } finally {
    request.mockRestore()
  }
})
