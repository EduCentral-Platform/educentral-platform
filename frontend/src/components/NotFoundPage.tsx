import type { ReactElement } from 'react'
import { Link } from 'react-router'

export function NotFoundPage(): ReactElement {
  return (
    <section className="mx-auto flex max-w-lg flex-col items-start gap-4 rounded-2xl border border-slate-800 bg-slate-900/60 p-8">
      <p className="text-sm font-semibold uppercase tracking-widest text-sky-400">Error 404</p>
      <h1 className="text-3xl font-bold tracking-tight">Página no encontrada</h1>
      <p className="text-slate-300">
        La ruta solicitada no existe o todavía no ha sido habilitada en la plataforma.
      </p>
      <Link
        to="/"
        className="mt-2 rounded-lg bg-sky-500 px-4 py-2 text-sm font-semibold text-slate-950 transition-colors hover:bg-sky-400"
      >
        Volver al inicio
      </Link>
    </section>
  )
}
