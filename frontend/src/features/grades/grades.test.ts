import { expect, it } from 'vitest'
import { changes, keyOf, valueSchema } from './grades'
it('preserva cero, permite quitar la nota y omite valores sin cambios', () => {
  const g = { enrollment_id: 'm', component_id: 'c', value: '0' }
  const key = keyOf(g)
  const cells = new Map([[key, g]])
  expect(changes({ [key]: '0' }, cells)).toEqual([])
  expect(changes({ [key]: '' }, cells)).toEqual([{ ...g, value: null }])
  const scale = valueSchema({ min_value: '0', max_value: '5' })
  for (const value of ['', '0', '5.00']) expect(scale.safeParse(value).success).toBe(true)
  for (const value of ['-1', '5.01', '2.666']) expect(scale.safeParse(value).success).toBe(false)
})
