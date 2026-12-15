import { expect, it } from 'vitest'

import { login, loginSchema } from './login'

it('identifica ambos campos obligatorios', () => {
  const result = loginSchema.safeParse({ email: '  ', password: '' })
  expect(result.error?.issues.map((issue) => issue.path)).toEqual([['email'], ['password']])
})

it.each(['usuario', 'a@', 'a b@colegio.edu'])('rechaza el correo %s', (email) => {
  expect(loginSchema.safeParse({ email, password: 'abcdefgh' }).success).toBe(false)
})

it('aplica el mínimo de ocho caracteres de la base', () => {
  const email = 'usuario@colegio.edu'
  expect(loginSchema.safeParse({ email, password: '1234567' }).success).toBe(false)
  expect(loginSchema.safeParse({ email, password: '12345678' }).success).toBe(true)
})

it('normaliza el correo y conserva la contraseña exacta', () => {
  const password = ' clave con espacios '
  expect(loginSchema.parse({ email: ' usuario@colegio.edu ', password })).toEqual({
    email: 'usuario@colegio.edu',
    password,
  })
})

it('informa que el servicio está pendiente sin conceder acceso', async () => {
  await expect(login({ email: 'usuario@colegio.edu', password: 'abcdefgh' })).resolves.toBe(
    'unavailable',
  )
})
