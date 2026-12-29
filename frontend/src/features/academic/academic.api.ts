import { z } from 'zod'
import { api, isApiError } from '../../lib/api/apiClient'
import { rows, type Catalog, type Resource, type Row } from './academic.types'

export async function list<R extends Resource>(
  kind: R,
  offset: number,
  signal: AbortSignal,
  campus_id?: string,
) {
  const page = z.object({
    items: z.array(rows[kind]),
    total: z.int().nonnegative(),
    offset: z.literal(offset),
    limit: z.int().positive(),
  })
  return page.parse(await api.get('/' + kind, { params: { offset, limit: 50, campus_id }, signal }))
}
export async function options(kind: Resource, signal: AbortSignal, campus?: string) {
  const result: { id: string; label: string }[] = []
  let offset = 0
  while (true) {
    const { items, total } = await list(kind, offset, signal, campus)
    for (const item of items) {
      if (
        item.status === 'active' &&
        (!campus || ('campus_id' in item && item.campus_id === campus))
      )
        result.push({
          id: item.id,
          label: 'year' in item ? String(item.year) : item.name,
        })
    }
    offset += items.length
    if (offset >= total) return result
    if (!items.length) throw new Error('Página incompleta')
  }
}
export async function save(
  kind: Catalog,
  token: string,
  row: Row | undefined,
  values?: Record<string, unknown>,
) {
  const opts = { headers: { 'X-CSRF-Token': token } }
  const path = '/' + kind
  if (!values && row) return api.delete<void>(path + '/' + row.id, opts)
  const body = { ...values }
  delete body.campus_id
  if (row && 'version' in row) body.expected_version = row.version
  const response = row
    ? await api.patch(path + '/' + row.id, body, opts)
    : await api.post(path, body, opts)
  return rows[kind].parse(response)
}
export async function openPeriod(token: string, id: string, version: number) {
  const response = await api.post(
    `/periods/${id}/open`,
    { expected_version: version },
    { headers: { 'X-CSRF-Token': token } },
  )
  return rows.periods.parse(response)
}
export function message(error: unknown) {
  if (isApiError(error)) {
    const codes: Record<string, string> = {
      CSRF_INVALID: 'La sesión expiró. Recarga la página para continuar.',
      AUTH_REQUIRED: 'Inicia sesión para continuar.',
      FORBIDDEN: 'No tienes permiso para esta operación.',
      NOT_FOUND: 'Recurso no disponible.',
      DUPLICATE: 'Ya existe un registro con esos datos.',
      REFERENCE_CONFLICT:
        'El registro tiene referencias activas o las fechas se solapan con otro registro.',
      VERSION_CONFLICT: 'Otro usuario modificó el registro. Recarga e intenta de nuevo.',
      PERIOD_STATE_CONFLICT: 'El estado del periodo no permite esa operación.',
      INVALID_WEIGHT_SUM: 'Los pesos de los periodos vigentes deben sumar 100 %.',
      INVALID_INPUT: 'Revisa los campos, las fechas y las referencias seleccionadas.',
    }
    if (codes[error.code]) return codes[error.code]
    const errors: Record<number, string> = {
      401: 'Inicia sesión para continuar.',
      403: 'No tienes permiso para esta operación.',
      404: 'Recurso no disponible.',
      409: 'Conflicto de datos. Revisa referencias y actualiza el registro.',
      422: 'Revisa los campos y las fechas.',
      429: 'Demasiadas solicitudes. Espera e inténtalo nuevamente.',
    }
    if (errors[error.status]) return errors[error.status]
  }
  return 'No se pudo completar la operación. Inténtalo de nuevo.'
}
