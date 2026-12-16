import { api, isApiError } from '../../lib/api/apiClient'
import {
  assignmentCreateSchema,
  assignmentListSchema,
  assignmentPatchSchema,
  assignmentSchema,
  groupsSchema,
  subjectsSchema,
  teachersSchema,
  type AssignmentCreate,
  type AssignmentPatch,
} from './assignments.types'

const PAGE_SIZE = 100

async function readAll<T>(
  path: string,
  schema: {
    parse: (value: unknown) => { items: T[]; limit: number; offset: number; total: number }
  },
  signal: AbortSignal,
): Promise<T[]> {
  const all: T[] = []
  while (true) {
    const page = schema.parse(
      await api.get(`${path}`, {
        params: { limit: PAGE_SIZE, offset: all.length },
        signal,
      }),
    )
    if (page.offset !== all.length || (!page.items.length && all.length < page.total)) {
      throw new Error('La API devolvió una página incompleta.')
    }
    all.push(...page.items)
    if (all.length >= page.total) return all
  }
}

export async function listAssignments(
  params: { offset: number; group_id?: string; subject_id?: string; at?: string },
  signal: AbortSignal,
) {
  return assignmentListSchema.parse(
    await api.get('/assignments', { params: { limit: 50, ...params }, signal }),
  )
}

export async function getAssignment(id: string, signal: AbortSignal) {
  return assignmentSchema.parse(await api.get(`/assignments/${encodeURIComponent(id)}`, { signal }))
}

export const listGroups = (signal: AbortSignal) => readAll('/groups', groupsSchema, signal)
export const listSubjects = (signal: AbortSignal) => readAll('/subjects', subjectsSchema, signal)
export const listTeacherMemberships = (signal: AbortSignal) =>
  readAll('/users', teachersSchema, signal)

export function assignmentActions(csrfToken: string) {
  const options = { headers: { 'X-CSRF-Token': csrfToken } }
  return {
    async create(values: AssignmentCreate) {
      const body = assignmentCreateSchema.parse(values)
      return assignmentSchema.parse(await api.post('/assignments', body, options))
    },
    async updateEndDate(id: string, values: AssignmentPatch) {
      const body = assignmentPatchSchema.parse(values)
      return assignmentSchema.parse(
        await api.patch(`/assignments/${encodeURIComponent(id)}`, body, options),
      )
    },
    async deactivate(id: string) {
      const result = await api.delete<unknown>(`/assignments/${encodeURIComponent(id)}`, options)
      if (result !== undefined) throw new Error('Se esperaba una respuesta 204.')
    },
  }
}

export function requiresLogin(error: unknown) {
  return isApiError(error) && error.status === 401
}

export function assignmentErrorText(error: unknown) {
  if (!isApiError(error)) {
    return error instanceof Error && error.message === 'La API devolvió una página incompleta.'
      ? error.message
      : 'No se pudo consultar el servicio. Revisa la conexión e inténtalo de nuevo.'
  }
  if (error.status === 401) return 'Inicia sesión para continuar.'
  if (error.status === 403) return 'No tienes permiso para consultar o modificar este recurso.'
  if (error.status === 404) return 'La asignación o uno de sus catálogos ya no está disponible.'
  if (error.status === 409) return 'La asignación entra en conflicto con la configuración vigente.'
  if (error.status === 422) return 'Revisa los campos y las fechas de la asignación.'
  return 'Servicio no disponible. Inténtalo de nuevo más tarde.'
}
