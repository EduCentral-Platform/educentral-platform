import { z } from 'zod'

const id = z.uuid()
const status = z.enum(['active', 'inactive'])
const pageSchema = z.object({
  limit: z.number().int().positive(),
  offset: z.number().int().nonnegative(),
  total: z.number().int().nonnegative(),
})

export const assignmentSchema = z.object({
  id,
  teacher_membership_id: id,
  group_id: id,
  subject_id: id,
  start_date: z.iso.date(),
  end_date: z.iso.date().nullable(),
  status,
})
export type Assignment = z.infer<typeof assignmentSchema>
export const assignmentListSchema = pageSchema.extend({ items: z.array(assignmentSchema) })

export const assignmentCreateSchema = z
  .object({
    teacher_membership_id: id,
    group_id: id,
    subject_id: id,
    start_date: z.iso.date(),
    end_date: z.iso.date().nullable().optional(),
  })
  .refine((value) => !value.end_date || value.end_date >= value.start_date, {
    path: ['end_date'],
    message: 'La fecha final debe ser igual o posterior a la fecha inicial.',
  })
export type AssignmentCreate = z.infer<typeof assignmentCreateSchema>

export const assignmentPatchSchema = z.object({ end_date: z.iso.date().nullable() }).strict()
export type AssignmentPatch = z.infer<typeof assignmentPatchSchema>

export const groupsSchema = pageSchema.extend({
  items: z.array(
    z.object({
      id,
      name: z.string().min(1),
      shift_id: id,
      grade_level_id: id,
      academic_year_id: id,
      status,
    }),
  ),
})
export const subjectsSchema = pageSchema.extend({
  items: z.array(z.object({ id, name: z.string().min(1), code: z.string().min(1), status })),
})
export const teachersSchema = pageSchema.extend({
  items: z.array(
    z.object({
      id,
      user_id: id,
      email: z.string().email(),
      full_name: z.string().min(1),
      status,
      role_ids: z.array(id),
    }),
  ),
})
export type AssignmentGroup = z.infer<typeof groupsSchema>['items'][number]
export type AssignmentSubject = z.infer<typeof subjectsSchema>['items'][number]
export type TeacherMembership = z.infer<typeof teachersSchema>['items'][number]
