import { api, isApiError } from '../../lib/api/apiClient'
import {
  canConfirm,
  events,
  page,
  result,
  sessionDetails,
  type Attendance,
  type Correction,
} from './attendance.types'

const path = (id: string) => '/class-sessions/' + encodeURIComponent(id)
export async function readAttendance(id: string, signal: AbortSignal) {
  const items: Attendance['items'] = []
  let first: Attendance | undefined
  const seen = new Set<string>()
  while (true) {
    const current = page.parse(
      await api.get(path(id) + '/attendance', {
        params: { limit: 100, offset: items.length },
        signal,
      }),
    )
    first ??= current
    if (
      current.session_id !== id ||
      current.offset !== items.length ||
      current.version !== first.version ||
      current.status !== first.status ||
      current.total !== first.total ||
      current.items.length > current.limit
    )
      throw new Error('Lista inconsistente')
    for (const item of current.items) {
      if (seen.has(item.enrollment_id)) throw new Error('Matrícula duplicada')
      seen.add(item.enrollment_id)
      items.push(item)
    }
    if (items.length === current.total) return { ...first, items }
    if (!current.items.length || items.length > current.total) throw new Error('Lista incompleta')
  }
}
export async function details(id: string, signal: AbortSignal) {
  const info = sessionDetails.parse(await api.get(path(id), { signal }))
  if (info.id !== id) throw new Error('Sesión incorrecta')
  return info
}
export async function history(id: string, signal: AbortSignal) {
  const items: AuditEvent[] = []
  while (true) {
    const response = events.parse(
      await api.get('/audit-events', {
        signal,
        params: { entity_id: id, limit: 100, offset: items.length },
      }),
    )
    if (response.offset !== items.length || response.items.some((item) => item.entity_id !== id))
      throw new Error('Historial inconsistente')
    items.push(...response.items)
    if (items.length === response.total)
      return items.sort((a, b) => Date.parse(b.created_at) - Date.parse(a.created_at))
    if (!response.items.length || items.length > response.total)
      throw new Error('Historial incompleto')
  }
}
type AuditEvent = ReturnType<typeof events.parse>['items'][number]
export async function submit(data: Attendance, token: string, key: string, change?: Correction) {
  if (change ? data.status !== 'completed' : !canConfirm(data))
    throw new Error('Operación no válida')
  const response = result.parse(
    await api.post(
      path(data.session_id) + (change ? '/corrections' : '/confirm'),
      { expected_version: data.version, ...change },
      { headers: { 'X-CSRF-Token': token, 'Idempotency-Key': key } },
    ),
  )
  if (response.session_id !== data.session_id || response.status !== 'completed')
    throw new Error('Respuesta inesperada')
  return response
}
export function errorText(error: unknown) {
  if (isApiError(error)) {
    if (error.code === 'ATTENDANCE_INCOMPLETE')
      return 'Faltan estudiantes por marcar. Revisa el borrador.'
    switch (error.status) {
      case 401:
        return 'Inicia sesión para continuar.'
      case 403:
        return 'No tienes permiso para esta acción.'
      case 404:
        return 'Este recurso no está disponible.'
      case 409:
        return 'La sesión cambió. Revisa los datos actualizados antes de continuar.'
      case 422:
        return 'Revisa los datos enviados e inténtalo de nuevo.'
    }
  }
  return 'No se pudo verificar la respuesta del servicio. Inténtalo de nuevo.'
}
