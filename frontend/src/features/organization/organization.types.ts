import { z } from 'zod'

const id = z.uuid()
const status = z.enum(['active', 'inactive'])
const pageSchema = z.object({
  limit: z.int().positive(),
  offset: z.int().nonnegative(),
  total: z.int().nonnegative(),
})

export const catalogStatusSchema = status
export type CatalogStatus = z.infer<typeof catalogStatusSchema>

export const institutionSchema = z.object({
  id,
  name: z.string().min(1),
  legal_name: z.string().nullable(),
  nit: z.string().nullable(),
  timezone: z.string().min(1),
  primary_color: z
    .string()
    .regex(/^#[0-9A-Fa-f]{6}$/, 'Color hexadecimal inválido.')
    .nullable(),
  slug: z.string().min(1),
  status,
  has_logo: z.boolean(),
  version: z.int().positive(),
})
export type Institution = z.infer<typeof institutionSchema>

export const campusSchema = z.object({
  id,
  name: z.string().min(1),
  address: z.string().nullable(),
  status,
})
export type Campus = z.infer<typeof campusSchema>
export const campusesSchema = pageSchema.extend({ items: z.array(campusSchema) })

export const apiTimePattern = /^([01]\d|2[0-3]):[0-5]\d:[0-5]\d$/
export const inputTimePattern = /^([01]\d|2[0-3]):[0-5]\d$/

export const shiftSchema = z.object({
  id,
  campus_id: id,
  name: z.string().min(1),
  start_time: z.string().regex(apiTimePattern, 'Hora de inicio inválida.'),
  end_time: z.string().regex(apiTimePattern, 'Hora de fin inválida.'),
  status,
})
export type Shift = z.infer<typeof shiftSchema>
export const shiftsSchema = pageSchema.extend({ items: z.array(shiftSchema) })

export type CampusInput = { name: string; address: string | null }
export type ShiftInput = {
  campus_id: string
  name: string
  start_time: string
  end_time: string
}
export type ShiftUpdate = { name: string; start_time: string; end_time: string }
export type InstitutionUpdate = {
  name: string
  legal_name: string | null
  nit: string | null
  timezone: string
  primary_color: string | null
  expected_version: number
}

export function isValidTimeZone(value: string): boolean {
  if (!value.trim()) return false
  try {
    new Intl.DateTimeFormat('es-CO', { timeZone: value }).format(0)
    return true
  } catch {
    return false
  }
}

export const institutionFormSchema = z.object({
  name: z
    .string()
    .trim()
    .min(1, 'Escribe el nombre de la institución.')
    .max(160, 'Máximo 160 caracteres.'),
  legal_name: z.string().trim().max(160, 'Máximo 160 caracteres.'),
  nit: z.string().trim().max(20, 'Máximo 20 caracteres.'),
  timezone: z
    .string()
    .trim()
    .min(1, 'Escribe la zona horaria.')
    .max(64, 'Máximo 64 caracteres.')
    .refine(isValidTimeZone, 'Usa una zona horaria IANA válida, por ejemplo America/Bogota.'),
  primary_color: z
    .string()
    .trim()
    .refine(
      (value) => value === '' || /^#[0-9A-Fa-f]{6}$/.test(value),
      'Usa un color hexadecimal de 6 dígitos, por ejemplo #090E3F.',
    ),
})
export type InstitutionFormValues = z.infer<typeof institutionFormSchema>

export function institutionFormValues(institution: Institution): InstitutionFormValues {
  return {
    name: institution.name,
    legal_name: institution.legal_name ?? '',
    nit: institution.nit ?? '',
    timezone: institution.timezone,
    primary_color: institution.primary_color ?? '',
  }
}

export function institutionUpdate(
  values: InstitutionFormValues,
  version: number,
): InstitutionUpdate {
  return {
    name: values.name,
    legal_name: values.legal_name || null,
    nit: values.nit || null,
    timezone: values.timezone,
    primary_color: values.primary_color || null,
    expected_version: version,
  }
}

export const MAX_LOGO_BYTES = 2_097_152
export const LOGO_TYPES = ['image/png', 'image/jpeg'] as const

export const logoFormSchema = z.object({
  file: z
    .custom<File>((value) => typeof File !== 'undefined' && value instanceof File, {
      error: 'Selecciona un archivo PNG o JPEG.',
    })
    .refine(
      (file) => (LOGO_TYPES as readonly string[]).includes(file.type),
      'Solo se permiten imágenes PNG o JPEG.',
    )
    .refine((file) => file.size > 0, 'El archivo está vacío.')
    .refine((file) => file.size <= MAX_LOGO_BYTES, 'El logo no puede superar 2 MiB.'),
})
export type LogoFormValues = z.infer<typeof logoFormSchema>

export const campusFormSchema = z.object({
  name: z
    .string()
    .trim()
    .min(1, 'Escribe el nombre de la sede.')
    .max(120, 'Máximo 120 caracteres.'),
  address: z.string().trim().max(250, 'Máximo 250 caracteres.'),
})
export type CampusFormValues = z.infer<typeof campusFormSchema>

export function campusInput(values: CampusFormValues): CampusInput {
  return { name: values.name, address: values.address || null }
}

export const shiftFormSchema = z
  .object({
    name: z
      .string()
      .trim()
      .min(1, 'Escribe el nombre de la jornada.')
      .max(120, 'Máximo 120 caracteres.'),
    start_time: z
      .string()
      .min(1, 'Escribe la hora de inicio.')
      .regex(inputTimePattern, 'Usa el formato HH:mm.'),
    end_time: z
      .string()
      .min(1, 'Escribe la hora de fin.')
      .regex(inputTimePattern, 'Usa el formato HH:mm.'),
  })
  .refine(
    (value) =>
      !inputTimePattern.test(value.start_time) ||
      !inputTimePattern.test(value.end_time) ||
      value.end_time > value.start_time,
    {
      path: ['end_time'],
      message: 'La hora de fin debe ser mayor que la hora de inicio.',
    },
  )
export type ShiftFormValues = z.infer<typeof shiftFormSchema>

export function toApiTime(value: string): string {
  return value.length === 5 ? `${value}:00` : value
}

export function fromApiTime(value: string): string {
  return value.slice(0, 5)
}

export function shiftRange(shift: Pick<Shift, 'start_time' | 'end_time'>): string {
  return `${fromApiTime(shift.start_time)} – ${fromApiTime(shift.end_time)}`
}
