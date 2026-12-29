import { z } from 'zod'

export const labels = {
  'grade-levels': 'Grados',
  groups: 'Grupos',
  subjects: 'Materias',
  periods: 'Periodos',
  'academic-years': 'Años académicos',
}
export type Catalog = 'academic-years' | 'grade-levels' | 'groups' | 'subjects' | 'periods'
export type Resource = Catalog | 'campuses' | 'shifts' | 'academic-years'
const name = z.string().trim().min(1, 'Escribe un nombre.').max(160, 'Máximo 160 caracteres.')
const id = z.uuid('Selecciona una opción.')
const date = z.iso.date('Fecha inválida.')
const period = z.object({
  name,
  start_date: date,
  end_date: date,
  weight_percent: z
    .string()
    .regex(
      /^(100(\.0{1,2})?|[0-9]{1,2}(\.[0-9]{1,2})?)$/,
      'Usa de 0 a 100 con máximo dos decimales.',
    ),
})
const grade = z.object({ name, order_index: z.int().min(0).max(32767) })
const subject = z.object({
  name,
  code: z.string().trim().min(1, 'Escribe el código.').max(40, 'Máximo 40 caracteres.'),
})
const group = z.object({ name, shift_id: id, grade_level_id: id, academic_year_id: id })
const academicYear = z.object({
  start_date: date,
  end_date: date,
})
const yearRange = (v: { start_date: string; end_date: string }) => v.end_date >= v.start_date
const yearRangeMessage = {
  path: ['end_date'],
  message: 'El fin debe ser igual o posterior al inicio.',
}
export function formSchema(kind: Catalog, edit: boolean) {
  switch (kind) {
    case 'academic-years':
      return (
        edit
          ? academicYear
          : academicYear.extend({
              year: z
                .string()
                .regex(/^\d+$/, 'Escribe un año de cuatro cifras.')
                .transform(Number)
                .pipe(z.int().min(1900, 'Mínimo 1900.').max(9999, 'Máximo 9999.')),
            })
      ).refine(yearRange, yearRangeMessage)
    case 'grade-levels':
      return grade.extend({
        order_index: z
          .string()
          .regex(/^\d+$/, 'Escribe un entero positivo o cero.')
          .transform(Number)
          .pipe(z.int().max(32767, 'Máximo 32767.')),
      })
    case 'subjects':
      return edit ? z.object({ name }) : subject
    case 'groups':
      return edit ? z.object({ name }) : group.extend({ campus_id: id })
    case 'periods':
      return (edit ? period : period.extend({ academic_year_id: id })).refine(
        (v) => v.end_date >= v.start_date,
        { path: ['end_date'], message: 'El fin debe ser igual o posterior al inicio.' },
      )
  }
}
const base = z.object({ id, status: z.enum(['active', 'inactive']) })
export const rows = {
  'grade-levels': base.extend(grade.shape),
  subjects: base.extend(subject.shape),
  groups: base.extend(group.shape),
  periods: base.extend({
    ...period.shape,
    academic_year_id: id,
    status: z.enum(['planned', 'open', 'closed', 'inactive']),
    version: z.int().positive(),
  }),
  campuses: base.extend({ name }),
  shifts: base.extend({ name, campus_id: id }),
  'academic-years': base.extend({
    year: z.int(),
    start_date: date,
    end_date: date,
  }),
}
export type Row = z.infer<(typeof rows)[Catalog]>

export function rowLabel(row: Row) {
  return 'year' in row ? String(row.year) : row.name
}
