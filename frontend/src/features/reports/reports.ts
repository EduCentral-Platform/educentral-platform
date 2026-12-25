import { z } from 'zod'
import { API_BASE_URL, ApiError } from '../../lib/api/apiClient'
const count = z.int().nonnegative()
export const report = z.object({
  items: z.array(
    z.object({
      enrollment_id: z.uuid(),
      assignment_id: z.uuid(),
      period_id: z.uuid(),
      final_grade: z.string().nullable(),
      attendance_confirmed: count,
      attendance_present_or_late: count,
      pending_required_grades: count,
    }),
  ),
  total: count,
  offset: count,
  limit: z.int().positive(),
})
export const dimensions = [
  ['period_id', 'Periodo', 'periods'],
  ['campus_id', 'Sede', 'campuses'],
  ['shift_id', 'Jornada', 'shifts'],
  ['group_id', 'Grupo', 'groups'],
  ['assignment_id', 'Asignación', 'assignments'],
] as const
export function filters(values: Record<string, string>) {
  const params: Record<string, string> = {}
  for (const [key] of dimensions) if (values[key]) params[key] = z.uuid().parse(values[key])
  return params
}
export async function download(
  path: string,
  mime: 'text/csv' | 'application/pdf',
  name: string,
  signal: AbortSignal,
) {
  const response = await fetch(API_BASE_URL.replace(/\/$/, '') + path, {
    headers: { Accept: mime },
    credentials: 'same-origin',
    redirect: 'error',
    cache: 'no-store',
    signal,
  })
  if (!response.ok) throw new ApiError(response.status, 'Descarga fallida')
  if (response.headers.get('content-type')?.split(';')[0] !== mime)
    throw new Error('Formato inesperado')
  const file = await response.blob()
  signal.throwIfAborted()
  if (!file.size) throw new Error('Archivo vacío')
  const link = document.createElement('a')
  link.href = URL.createObjectURL(file)
  link.download = name
  try {
    link.click()
  } finally {
    setTimeout(() => URL.revokeObjectURL(link.href), 1000)
  }
}
