import { useQuery } from '@tanstack/react-query'

import { formatPercent } from './lib/format'
import { RolesPanel } from './RolesPanel'

type Health = {
  status: string
  service: string
  version: string
}

async function fetchHealth(): Promise<Health> {
  const response = await fetch('/api/v1/health')

  if (!response.ok) {
    throw new Error('API no disponible')
  }

  return (await response.json()) as Health
}

const stack = [
  'React + TypeScript + Vite',
  'Tailwind CSS',
  'TanStack Query',
  'React Hook Form + Zod',
  'Recharts',
]

export default function App() {
  const health = useQuery({ queryKey: ['health'], queryFn: fetchHealth, retry: false })
  const apiStatus = health.isSuccess ? health.data.status : health.isError ? 'sin conexión' : '...'

  return (
    <main className="min-h-screen bg-slate-950 px-6 py-12 text-slate-100">
      <div className="mx-auto flex max-w-4xl flex-col gap-8">
        <header className="flex flex-col gap-3">
          <p className="text-sm font-semibold uppercase tracking-[0.3em] text-sky-400">
            Plataforma educativa
          </p>
          <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">EduCentral</h1>
          <p className="max-w-2xl text-lg text-slate-300">
            Registros académicos confiables para reducir trabajo manual y facilitar decisiones
            institucionales.
          </p>
        </header>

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

        <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
          <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
            Stack aprobado
          </h2>
          <ul className="mt-4 grid gap-2 text-slate-200 sm:grid-cols-2">
            {stack.map((item) => (
              <li key={item} className="flex items-center gap-2">
                <span aria-hidden="true" className="size-2 rounded-full bg-emerald-400" />
                {item}
              </li>
            ))}
          </ul>
        </section>

        <footer className="text-sm text-slate-500">
          Esqueleto del monorepo. Los datos mostrados son sintéticos.
        </footer>
      </div>
      <RolesPanel />
    </main>
  )
}
