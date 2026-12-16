import { z } from 'zod'

import type { Login } from './login.types'

export const loginSchema = z.object({
  email: z
    .string()
    .trim()
    .min(1, 'Ingresa tu correo institucional.')
    .pipe(z.email('Ingresa un correo válido.')),
  password: z
    .string()
    .min(1, 'Ingresa tu contraseña.')
    .pipe(z.string().min(8, 'La contraseña debe tener al menos 8 caracteres.')),
})

export const loginErrors = {
  invalid: 'Datos incorrectos. Revisa el correo y la contraseña.',
  unavailable: 'El inicio de sesión aún no está disponible.',
  connection: 'No se pudo conectar con el servicio. Inténtalo de nuevo.',
}

// El backend aún no ofrece autenticación. No transmitir ni persistir credenciales.
export const login: Login = () => Promise.resolve('unavailable')
