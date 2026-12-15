import type { ReactElement } from 'react'

import { LoginForm } from './LoginForm'

export function LoginPage(): ReactElement {
  return (
    <section className="mx-auto max-w-md rounded-2xl border border-slate-800 bg-slate-900/60 p-8">
      <div className="flex flex-col gap-2">
        <p className="text-xs font-semibold uppercase tracking-[0.25em] text-sky-400">Acceso</p>
        <h1 className="text-2xl font-bold tracking-tight">Iniciar sesión</h1>
        <p className="text-sm text-slate-400">
          Formulario base con React Hook Form, listo para conectar con la API de sesión.
        </p>
      </div>

      <LoginForm />
    </section>
  )
}
