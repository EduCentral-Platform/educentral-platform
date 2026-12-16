import type { z } from 'zod'

import type { loginErrors, loginSchema } from './login'

export type LoginValues = z.infer<typeof loginSchema>
export type LoginError = keyof typeof loginErrors
export type LoginResult = LoginError | undefined
export type Login = (credentials: LoginValues) => Promise<LoginResult>

export type LoginFormProps = {
  authenticate?: Login
}
