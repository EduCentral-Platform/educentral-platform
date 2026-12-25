import type { ReactNode } from 'react'
import { Link, Navigate } from 'react-router'
import { useUsersSession } from '../users/useUsersSession'
import type { Session } from '../users/users.types'
import { errorText } from './sessions'
import { isApiError } from '../../lib/api/apiClient'

export function Workspace({
  title,
  permission,
  children,
}: {
  title: string
  permission: string
  children: (session: Session, scope: string) => ReactNode
}) {
  const { profile, access, session } = useUsersSession()
  if (session.isPending) return <p role="status">Verificando sesión…</p>
  if (isApiError(session.error) && session.error.status === 401)
    return <Navigate to="/login" replace />
  if (
    !profile ||
    !access?.institution ||
    !profile.effective_grants.some((g) => g.permission_code === permission)
  )
    return (
      <p role="alert">
        {session.error ? errorText(session.error) : 'Acceso restringido.'}{' '}
        <Link to="/">Inicio</Link>
      </p>
    )
  const scope = profile.user_id + access.institution.id
  return (
    <main key={scope} className="min-h-screen bg-slate-100 text-slate-900 scheme-light">
      <div className="mx-auto max-w-6xl px-4 py-8 sm:px-10">
        <div className="flex flex-wrap justify-between gap-3">
          <Link className="font-bold text-blue-800" to="/">
            EduCentral · Inicio
          </Link>
          {access.institution.name}
        </div>
        <h1 className="my-8 text-3xl font-bold tracking-tight">{title}</h1>
        <section className="space-y-5 rounded-2xl bg-white p-4 shadow-sm sm:p-7 [&_button]:cursor-pointer [&_button]:rounded-lg [&_button]:bg-blue-800 [&_button]:px-4 [&_button]:py-2 [&_button]:text-white [&_button:disabled]:cursor-not-allowed [&_button:disabled]:opacity-50 [&_input]:max-w-full [&_input]:rounded-md [&_input]:border [&_input]:p-2 [&_select]:max-w-full [&_select]:rounded-md [&_select]:border [&_select]:p-2 [&_label]:grid [&_label]:gap-1 [&_th]:p-2 [&_td]:border-t [&_td]:border-slate-200 [&_td]:p-2 [&_[role=alert]]:text-red-800 [&_[role=status]]:text-teal-800">
          {children(profile, scope)}
        </section>
      </div>
    </main>
  )
}
