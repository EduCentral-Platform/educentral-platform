import type { ReactElement } from 'react'
import { Link } from 'react-router'
import { useUsersSession } from '../users/useUsersSession'

import { formatPercent } from '../../lib/format'
import { useHealthQuery } from './useHealthQuery'

const stack: readonly string[] = [
  'React + TypeScript + Vite',
  'React Router',
  'Tailwind CSS',
  'TanStack Query',
  'React Hook Form + Zod',
  'Recharts',
]

export function HomePage(): ReactElement {
  const health = useHealthQuery()
  const { profile, access } = useUsersSession()
  const apiStatus: string = health.isSuccess
    ? health.data.status
    : health.isError
      ? 'sin conexión'
      : '...'

  return (
    <div className="flex flex-col gap-8">
      <section className="flex flex-col gap-3">
        <p className="text-sm font-semibold uppercase tracking-[0.3em] text-sky-400">
          Plataforma educativa
        </p>
        <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">EduCentral</h1>
        <p className="max-w-2xl text-lg text-slate-300">
          Registros académicos confiables para reducir trabajo manual y facilitar decisiones
          institucionales.
        </p>
      </section>

      {access?.roles && (
        <Link
          className="w-fit rounded-lg bg-white px-5 py-3 font-semibold text-slate-950 focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-white"
          to="/admin/roles"
        >
          Roles y permisos →
        </Link>
      )}

      {profile?.effective_grants.some((g) => g.permission_code === 'sessions.read') && (
        <Link
          className="w-fit rounded-lg bg-white px-5 py-3 font-semibold text-slate-950"
          to="/admin/sesiones"
        >
          Planificar sesiones →
        </Link>
      )}
      {access?.users && (
        <Link
          className="w-fit rounded-lg bg-white px-5 py-3 font-semibold text-slate-950 focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-white"
          to="/admin/usuarios"
        >
          Gestionar usuarios →
        </Link>
      )}

      {(access?.assignmentsRead || access?.assignmentsManage) && (
        <Link
          className="w-fit rounded-lg bg-white px-5 py-3 font-semibold text-slate-950 focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-white"
          to="/admin/asignaciones"
        >
          Gestionar asignaciones →
        </Link>
      )}

      {profile?.effective_grants.some((g) => g.permission_code === 'reports.read') && (
        <Link
          className="w-fit rounded-lg bg-white px-5 py-3 font-semibold text-slate-950"
          to="/informes"
        >
          Informes académicos →
        </Link>
      )}
      <section className="grid gap-4 sm:grid-cols-2">
        <article className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
          <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
            Estado de la API
          </h2>
          <p className="mt-3 text-2xl font-semibold capitalize">{apiStatus}</p>
          <p className="mt-1 text-sm text-slate-400">
            {health.isSuccess ? `${health.data.service} v${health.data.version}` : 'Healthcheck'}
          </p>
        </article>

        <article className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
          <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
            Cumplimiento de ejemplo
          </h2>
          <p className="mt-3 text-2xl font-semibold">{formatPercent(0.973)}</p>
          <p className="mt-1 text-sm text-slate-400">
            Dato sintético para verificar el formateo regional.
          </p>
        </article>
      </section>

      {profile?.effective_grants.some((g) => g.permission_code === 'bulletins.issue') && (
        <Link
          className="w-fit rounded-lg bg-white px-5 py-3 font-semibold text-slate-950"
          to="/boletines"
        >
          Emitir boletines →
        </Link>
      )}
      <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
        <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
          Stack aprobado
        </h2>
        <ul className="mt-4 grid gap-2 text-slate-200 sm:grid-cols-2">
          {stack.map((item: string) => (
            <li key={item} className="flex items-center gap-2">
              <span aria-hidden="true" className="size-2 rounded-full bg-emerald-400" />
              {item}
            </li>
          ))}
        </ul>
      </section>
    </div>
  )
}
