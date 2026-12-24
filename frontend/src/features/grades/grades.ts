import { z } from 'zod'
import { api } from '../../lib/api/apiClient'
const decimal = z.string().regex(/^-?(0|[1-9][0-9]{0,2})(\.[0-9]{1,2})?$/)
const id = z.uuid()
export const scheme = z.object({
  id,
  period_id: id,
  assignment_id: id,
  scale: z.object({ min_value: decimal, max_value: decimal }),
  components: z.array(z.object({ id, name: z.string(), required: z.boolean() })).min(1),
})
export type Scheme = z.infer<typeof scheme>
export function valueSchema(scale: Scheme['scale']) {
  return z.union([
    z.literal(''),
    decimal.refine(
      (v) => Number(v) >= Number(scale.min_value) && Number(v) <= Number(scale.max_value),
    ),
  ])
}
const record = z.object({ component_id: id, enrollment_id: id, value: decimal.nullable() })
export type Grade = z.infer<typeof record>
export const keyOf = (g: Pick<Grade, 'enrollment_id' | 'component_id'>) =>
  g.enrollment_id + '_' + g.component_id
export async function loadGrades(s: Scheme, signal: AbortSignal) {
  const period = z
    .object({ status: z.enum(['planned', 'open', 'closed', 'inactive']) })
    .parse(await api.get('/periods/' + s.period_id, { signal }))
  const cells = new Map<string, Grade>()
  const students = new Set<string>()
  let version: number | undefined
  for (;;) {
    const page = z
      .object({
        scheme_id: z.literal(s.id),
        version: z.int().positive(),
        items: z.array(record),
        offset: z.literal(cells.size),
        total: z.int().nonnegative(),
      })
      .parse(
        await api.get('/grading-schemes/' + s.id + '/grades', {
          signal,
          params: { offset: cells.size, limit: 50 },
        }),
      )
    if (version !== undefined && version !== page.version) throw new Error('Versión inconsistente')
    version = page.version
    for (const g of page.items) {
      if (cells.has(keyOf(g)) || !s.components.some((c) => c.id === g.component_id))
        throw new Error('Registro inválido')
      cells.set(keyOf(g), g)
      students.add(g.enrollment_id)
    }
    if (cells.size >= page.total)
      return { version, cells, students: [...students], open: period.status === 'open' }
    if (!page.items.length) throw new Error('Página incompleta')
  }
}
export function changes(values: Record<string, string>, cells: Map<string, Grade>) {
  return Object.entries(values).flatMap(([key, value]) => {
    const old = cells.get(key)
    if (!old || value === (old.value ?? '')) return []
    return [{ ...old, value: value === '' ? null : value }]
  })
}
