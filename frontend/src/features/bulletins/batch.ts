import { z } from 'zod'
import { api, isApiError } from '../../lib/api/apiClient'
import { errorText } from '../sessions/sessions'
const id = z.uuid()
export const term = z.object({
  id,
  name: z.string(),
  status: z.string(),
  academic_year_id: id,
  start_date: z.iso.date(),
  end_date: z.iso.date(),
})
export const group = z.object({ id, name: z.string(), academic_year_id: id })
export const revision = z.object({ id, period_id: id, revision: z.int().positive() })
export const enrollment = z.object({
  id,
  group_id: id,
  start_date: z.iso.date(),
  end_date: z.iso.date().nullable(),
})
export type Result = { member: string; pdf?: string; error?: string }
export async function issue(
  members: string[],
  revisionId: string,
  headers: Record<string, string>,
  signal: AbortSignal,
  progress: (results: Result[]) => void,
) {
  const results: Result[] = []
  for (const member of new Set(members)) {
    signal.throwIfAborted()
    try {
      const response = await api.post(
        '/bulletins',
        { revision_id: revisionId, enrollment_id: member },
        { headers, signal },
      )
      const pdf = z
        .object({ id, revision_id: z.literal(revisionId), enrollment_id: z.literal(member) })
        .parse(response)
      results.push({ member, pdf: pdf.id })
    } catch (error) {
      signal.throwIfAborted()
      results.push({ member, error: errorText(error) })
      if (!isApiError(error) || ![404, 409, 422].includes(error.status)) {
        progress([...results])
        throw error
      }
    }
    progress([...results])
  }
}
