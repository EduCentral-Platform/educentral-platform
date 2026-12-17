import { zodResolver } from '@hookform/resolvers/zod'
import { type ReactElement, useRef, useState } from 'react'
import { useForm } from 'react-hook-form'

import { useNavigate } from 'react-router'
import { useQueryClient } from '@tanstack/react-query'
import { readSession } from '../users/users.api'
import { destination, login, loginErrors, loginSchema } from './login'
import type { LoginValues, LoginError, LoginFormProps } from './login.types'

export function LoginForm({ authenticate = login }: LoginFormProps): ReactElement {
  const {
    register,
    handleSubmit,
    formState: { errors },
    setFocus,
  } = useForm<LoginValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: '', password: '' },
  })
  const navigate = useNavigate()
  const client = useQueryClient()
  const busy = useRef(false)
  const [pending, setPending] = useState(false)
  const [failure, setFailure] = useState<LoginError>()
  const invalid = failure === 'invalid'

  const submit = async (credentials: LoginValues) => {
    if (busy.current) return
    busy.current = true
    setPending(true)
    setFailure(undefined)
    try {
      const result = await authenticate(credentials)
      if (typeof result !== 'string') {
        client.clear()
        try {
          const profile = await readSession()
          if (profile.user_id !== result.user_id) return setFailure('session')
          await navigate(destination(profile), { replace: true })
        } catch {
          setFailure('session')
        }
        return
      }
      setFailure(result)
      if (result === 'invalid') setFocus('password')
    } catch {
      setFailure('connection')
    } finally {
      busy.current = false
      setPending(false)
    }
  }

  return (
    <form
      noValidate
      onSubmit={(event) => void handleSubmit(submit)(event)}
      onChange={() => setFailure(undefined)}
    >
      <p className="caption access">ACCESO INSTITUCIONAL</p>
      <h1>
        Iniciar sesión<span>.</span>
      </h1>
      <p className="description">Usa tu cuenta del colegio para continuar.</p>
      <div className="login-field">
        <label htmlFor="email">Correo institucional</label>
        <input
          id="email"
          type="email"
          autoComplete="username"
          autoCapitalize="none"
          required
          readOnly={pending}
          aria-invalid={!!errors.email}
          aria-describedby={errors.email && 'email-error'}
          {...register('email')}
        />
        {errors.email && (
          <p id="email-error" role="alert">
            {errors.email.message}
          </p>
        )}
      </div>
      <div className="login-field">
        <label htmlFor="password">Contraseña</label>
        <input
          id="password"
          type="password"
          autoComplete="current-password"
          required
          readOnly={pending}
          aria-invalid={!!errors.password || invalid}
          aria-describedby={errors.password || invalid ? 'password-error' : undefined}
          {...register('password')}
        />
        {(errors.password || failure) && (
          <p id="password-error" role="alert">
            {errors.password?.message ?? (failure && loginErrors[failure])}
          </p>
        )}
      </div>
      <button disabled={pending} type="submit">
        <span aria-live="polite">
          {pending ? 'Ingresando…' : invalid ? 'Corregir datos' : 'Ingresar'}
        </span>
        {!invalid && !pending && (
          <span aria-hidden="true" className="ml-4">
            →
          </span>
        )}
      </button>
    </form>
  )
}
