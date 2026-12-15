import { type FormEvent, type ReactElement, useState } from 'react'
import { type SubmitHandler, useForm } from 'react-hook-form'

import type { LoginFormProps, LoginValues } from './login.types'

export function LoginForm({ onSuccess }: LoginFormProps): ReactElement {
  const [submittedEmail, setSubmittedEmail] = useState<string | null>(null)

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<LoginValues>({
    defaultValues: {
      email: '',
      password: '',
    },
  })

  const onSubmit: SubmitHandler<LoginValues> = (values): void => {
    setSubmittedEmail(values.email)
    onSuccess?.(values)
  }

  return (
    <>
      <form
        noValidate
        onSubmit={(event: FormEvent<HTMLFormElement>): void => {
          void handleSubmit(onSubmit)(event)
        }}
        className="mt-6 flex flex-col gap-5"
      >
        <div className="flex flex-col gap-1.5">
          <label htmlFor="email" className="text-sm font-medium text-slate-200">
            Correo institucional
          </label>
          <input
            id="email"
            type="email"
            autoComplete="email"
            placeholder="docente@colegio.edu.co"
            className="rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-slate-100 placeholder:text-slate-500 focus:border-sky-400 focus:outline-none"
            {...register('email', {
              required: 'Ingresa tu correo institucional',
              pattern: {
                value: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
                message: 'Ingresa un correo electrónico válido',
              },
            })}
          />
          {errors.email ? <p className="text-xs text-rose-400">{errors.email.message}</p> : null}
        </div>

        <div className="flex flex-col gap-1.5">
          <label htmlFor="password" className="text-sm font-medium text-slate-200">
            Contraseña
          </label>
          <input
            id="password"
            type="password"
            autoComplete="current-password"
            placeholder="••••••••"
            className="rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-slate-100 placeholder:text-slate-500 focus:border-sky-400 focus:outline-none"
            {...register('password', {
              required: 'Ingresa tu contraseña',
              minLength: {
                value: 8,
                message: 'La contraseña debe tener al menos 8 caracteres',
              },
            })}
          />
          {errors.password ? (
            <p className="text-xs text-rose-400">{errors.password.message}</p>
          ) : null}
        </div>

        <button
          type="submit"
          className="rounded-lg bg-sky-500 px-4 py-2.5 text-sm font-semibold text-slate-950 transition-colors hover:bg-sky-400"
        >
          Entrar
        </button>
      </form>

      {submittedEmail ? (
        <p className="mt-4 rounded-lg border border-sky-500/30 bg-sky-500/10 p-3 text-xs text-sky-200">
          Validación local correcta para <span className="font-semibold">{submittedEmail}</span>. El
          endpoint de autenticación aún no está implementado en el backend.
        </p>
      ) : null}
    </>
  )
}
