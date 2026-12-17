import type { ReactElement } from 'react'
import { Link, NavLink, Outlet } from 'react-router'
import { useUsersSession } from '../features/users/useUsersSession'
import { LogoutButton } from '../features/login/LogoutButton'
import { RolesPanel } from '../RolesPanel'

type NavItem = {
  to: string
  label: string
  end: boolean
}

const navItems: readonly NavItem[] = [
  { to: '/', label: 'Inicio', end: true },
  { to: '/login', label: 'Iniciar sesión', end: false },
]

export function Layout(): ReactElement {
  const { profile, access } = useUsersSession()
  return (
    <div className="flex min-h-screen flex-col bg-slate-950 text-slate-100">
      <header className="border-b border-slate-800/80 bg-slate-950/90 backdrop-blur">
        <div className="mx-auto flex max-w-4xl items-center justify-between px-6 py-4">
          <Link to="/" className="flex items-center gap-2 font-bold tracking-tight text-slate-100">
            <span className="size-2.5 rounded-full bg-sky-400" aria-hidden="true" />
            <span>EduCentral</span>
          </Link>

          <nav aria-label="Navegación principal" className="flex items-center gap-2">
            {navItems
              .filter((item) => !profile || item.to !== '/login')
              .map((item: NavItem) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.end}
                  className={({ isActive }: { isActive: boolean }): string =>
                    [
                      'rounded-lg px-3 py-1.5 text-sm font-medium transition-colors',
                      isActive
                        ? 'bg-slate-800 text-sky-400'
                        : 'text-slate-300 hover:bg-slate-900 hover:text-slate-100',
                    ].join(' ')
                  }
                >
                  {item.label}
                </NavLink>
              ))}
            {profile && <LogoutButton token={profile.csrf_token} />}
          </nav>
        </div>
      </header>

      <main className="mx-auto w-full max-w-4xl flex-1 px-6 py-10">
        <Outlet />
        <div className="mt-8">
          {profile && access?.roles && (
            <RolesPanel key={profile.user_id + String(profile.active_institution_id)} />
          )}
        </div>
      </main>

      <footer className="border-t border-slate-900 px-6 py-6">
        <p className="mx-auto max-w-4xl text-sm text-slate-500">
          Esqueleto del monorepo. Los datos mostrados son sintéticos.
        </p>
      </footer>
    </div>
  )
}
