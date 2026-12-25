import { z } from 'zod'

import { api, isApiError } from '../../lib/api/apiClient'
import { accessFor, sessionSchema, type Session } from '../users/users.types'
import type { Login } from './login.types'

export const loginSchema = z.object({
  email: z
    .string()
    .trim()
    .min(1, 'Ingresa tu correo institucional.')
    .max(254, 'El correo admite hasta 254 caracteres.')
    .pipe(z.email('Ingresa un correo válido.')),
  password: z
    .string()
    .min(1, 'Ingresa tu contraseña.')
    .max(256, 'La contraseña admite hasta 256 caracteres.'),
})

export const loginErrors = {
  invalid: 'Datos incorrectos. Revisa el correo y la contraseña.',
  unavailable: 'El servicio no está disponible. Inténtalo más tarde.',
  connection: 'No se pudo conectar con el servicio. Inténtalo de nuevo.',
  csrf: 'La verificación de seguridad venció. Vuelve a intentarlo.',
  limited: 'Demasiados intentos. Espera antes de volver a ingresar.',
  validation: 'Revisa el formato del correo y la contraseña.',
  session: 'No se pudo confirmar la sesión. Comprueba que aceptas cookies y vuelve a intentarlo.',
}

export function destination(profile: Session) {
  const { users, roles, institutionManage } = accessFor(profile)
  if (users && !roles) return '/admin/usuarios'
  if (institutionManage && !users && !roles) return '/admin/institucion'
  return '/'
}

const csrfSchema = z.object({ csrf_token: z.string().min(32) })

export const login: Login = async (credentials) => {
  try {
    const token = csrfSchema.parse(await api.get('/auth/csrf'))
    const result = await api.post('/auth/login', credentials, {
      headers: { 'X-CSRF-Token': token.csrf_token },
    })
    return sessionSchema.parse(result)
  } catch (error) {
    if (!isApiError(error)) return error instanceof TypeError ? 'connection' : 'unavailable'
    switch (error.status) {
      case 401:
        return 'invalid'
      case 403:
        return 'csrf'
      case 422:
        return 'validation'
      case 429:
        return 'limited'
      default:
        return 'unavailable'
    }
  }
}
