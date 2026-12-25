import type { ReactElement, ReactNode } from 'react'
import { Link } from 'react-router'

import { formatPercent } from '../../lib/format'
import { LogoutButton } from '../login/LogoutButton'
import { useUsersSession } from '../users/useUsersSession'
import { accessFor } from '../users/users.types'
import { useHealthQuery } from './useHealthQuery'

type IconName =
  | 'account-balance'
  | 'arrow-right'
  | 'check-circle'
  | 'clipboard-check'
  | 'document'
  | 'grading'
  | 'robot'
  | 'school'
  | 'schedule'
  | 'shield'
  | 'teacher'
  | 'trending-up'
  | 'verified'

const iconGraphics: Record<IconName, ReactNode> = {
  'account-balance': (
    <>
      <path d="m3 10 9-6 9 6" />
      <path d="M5 10v8M9 10v8M15 10v8M19 10v8M3 21h18" />
    </>
  ),
  'arrow-right': <path d="M5 12h14m-6-6 6 6-6 6" />,
  'check-circle': (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="m8.5 12 2.3 2.3 4.7-4.8" />
    </>
  ),
  'clipboard-check': (
    <>
      <rect x="5" y="4" width="14" height="17" rx="2" />
      <path d="M9 4h6v3H9zM8.5 13l2.5 2.5 4.5-5" />
    </>
  ),
  document: (
    <>
      <path d="M6 3h9l4 4v14H6z" />
      <path d="M15 3v5h4M9 13h6M9 17h6" />
    </>
  ),
  grading: (
    <>
      <rect x="4" y="4" width="16" height="16" rx="2" />
      <path d="M8 9h8M8 13h5M8 17h3" />
    </>
  ),
  robot: (
    <>
      <rect x="4" y="7" width="16" height="12" rx="3" />
      <path d="M12 3v4M8.5 12h.01M15.5 12h.01M9 16h6" />
    </>
  ),
  school: (
    <>
      <path d="m3 10 9-5 9 5" />
      <path d="M5 9v10h14V9M9 19v-5h6v5" />
    </>
  ),
  schedule: (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="M12 7v5l3 2" />
    </>
  ),
  shield: (
    <>
      <path d="M12 3 5 6v6c0 4 3 7 7 9 4-2 7-5 7-9V6z" />
      <path d="m9 12 2 2 4-4" />
    </>
  ),
  teacher: (
    <>
      <circle cx="12" cy="6" r="3" />
      <path d="M6 21v-5c0-2 2-4 6-4s6 2 6 4v5" />
    </>
  ),
  'trending-up': <path d="m3 17 6-6 4 4 7-8M14 7h6v6" />,
  verified: (
    <>
      <path d="m12 3 2.2 1.6 2.7-.2 1 2.5 2.2 1.6-.8 2.6.8 2.6-2.2 1.6-1 2.5-2.7-.2L12 21l-2.2-1.6-2.7.2-1-2.5-2.2-1.6.8-2.6-.8-2.6 2.2-1.6 1-2.5 2.7.2z" />
      <path d="m8.5 12 2.3 2.3 4.7-4.8" />
    </>
  ),
}

function Icon({ name, className = 'size-5' }: { name: IconName; className?: string }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
      className={className}
    >
      {iconGraphics[name]}
    </svg>
  )
}

function LogoMark(): ReactElement {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      width="32"
      height="32"
      viewBox="0 0 170 170"
      aria-hidden="true"
      className="size-8 shrink-0"
    >
      <g stroke="#111111" fill="none" strokeWidth="11" strokeLinecap="round" strokeLinejoin="round">
        <path d="M54 88L10 64 77 27Q85 22 93 27L136 50 106 67A30 30 0 1 0 114 90L161 64M156 68V113M36 101V116Q36 124 44 128L78 146Q85 150 93 146L128 127Q134 123 134 115V101" />
      </g>
      <circle cx="85" cy="86" r="11" fill="#111111" />
    </svg>
  )
}

type Access = ReturnType<typeof accessFor>

function panelPath(access: Access | undefined): string {
  if (!access) return '/login'
  if (access.roles) return '/admin/roles'
  if (access.users) return '/admin/usuarios'
  if (access.assignmentsRead) return '/admin/asignaciones'
  if (access.institutionRead) return '/admin/institucion'
  return '/login'
}

const modules: readonly {
  id: string
  icon: IconName
  tone: string
  title: string
  description: ReactNode
  cta: string
}[] = [
  {
    id: 'asistencia',
    icon: 'clipboard-check',
    tone: 'bg-secondary-container text-on-secondary-container',
    title: 'Asistencia docente móvil-first',
    description: (
      <>
        Controles segmentados táctiles (Presente, Ausente, Tarde, Justificada) con nota por
        estudiante, barra de progreso y regla explícita: <em>sin registro no es ausente</em>.
      </>
    ),
    cta: 'Explorar Asistencia',
  },
  {
    id: 'calificaciones',
    icon: 'grading',
    tone: 'bg-primary-container text-on-primary-container',
    title: 'Calificaciones y cierre controlado',
    description:
      'Planillas con ponderación al 100%, validación automática entre 1.0 y 5.0, notas faltantes como N/D (nunca 0) y cierre de periodo con motivo obligatorio.',
    cta: 'Explorar Calificaciones',
  },
  {
    id: 'informes',
    icon: 'document',
    tone: 'bg-primary-container text-on-primary-container',
    title: 'Informes y boletines oficiales',
    description:
      'Filtros por sede, jornada, grupo y periodo con exportación CSV inmediata y vista previa de boletín lista para imprimir con el escudo y color de tu institución.',
    cta: 'Explorar Informes y Boletines',
  },
  {
    id: 'asistente',
    icon: 'robot',
    tone: 'bg-tertiary-container text-on-tertiary-container',
    title: 'Asistente EduContextual',
    description:
      'Respuestas operativas citando las secciones exactas del manual del colegio, con protección estricta de privacidad: nunca expone notas individuales ni datos personales.',
    cta: 'Explorar Asistente',
  },
]

const profiles: readonly { icon: IconName; title: string; description: string }[] = [
  {
    icon: 'account-balance',
    title: 'Rectoría',
    description:
      'Supervisa asistencia diaria por grado, detecta sesiones vencidas por docente, autoriza el cierre de periodo y emite boletines oficiales.',
  },
  {
    icon: 'shield',
    title: 'Administración',
    description:
      'Configura sedes, jornadas, grupos, escalas de evaluación, asignaciones docentes y control de permisos por institución.',
  },
  {
    icon: 'teacher',
    title: 'Docentes',
    description:
      'Pasan lista en menos de un minuto desde el celular y registran calificaciones con cálculo automático de definitiva sin hojas de cálculo.',
  },
]

const serviceLabel = {
  pending: 'Consultando servicio…',
  success: 'Servicio activo',
  error: 'Servicio sin conexión',
} as const

export function HomePage(): ReactElement {
  const health = useHealthQuery()
  const { profile, access } = useUsersSession()
  const canViewSessions = profile?.effective_grants.some(
    (g) => g.permission_code === 'sessions.read',
  )
  const canViewReports = profile?.effective_grants.some((g) => g.permission_code === 'reports.read')
  const canIssueBulletins = profile?.effective_grants.some(
    (g) => g.permission_code === 'bulletins.issue',
  )
  const primaryPanel = panelPath(access)
  const panel =
    primaryPanel !== '/login'
      ? primaryPanel
      : canViewSessions
        ? '/admin/sesiones'
        : canViewReports
          ? '/informes'
          : canIssueBulletins
            ? '/boletines'
            : '/login'
  const hasAdminAccess = panel !== '/login'
  const apiStatus = health.isSuccess
    ? serviceLabel.success
    : health.isError
      ? serviceLabel.error
      : serviceLabel.pending

  return (
    <div className="landing-page flex min-h-screen flex-col bg-background text-on-background">
      <header className="sticky top-0 z-30 border-b border-outline-variant bg-surface">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
          <Link
            to="/"
            aria-label="EduCentral, inicio"
            className="inline-flex items-center gap-2.5 rounded-lg focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-primary"
          >
            <LogoMark />
            <span className="text-lg font-semibold tracking-[-0.01em] text-on-surface">
              EduCentral
            </span>
          </Link>

          <nav aria-label="Navegación del sitio" className="hidden items-center gap-6 md:flex">
            <a
              href="#roles"
              className="text-sm font-semibold text-on-surface-variant transition-colors hover:text-primary"
            >
              Roles
            </a>
            <a
              href="#cumplimiento"
              className="text-sm font-semibold text-on-surface-variant transition-colors hover:text-primary"
            >
              Políticas de seguridad
            </a>
            <a
              href="#contacto"
              className="text-sm font-semibold text-on-surface-variant transition-colors hover:text-primary"
            >
              Contáctanos
            </a>
          </nav>

          <div className="flex shrink-0 items-center gap-2 sm:gap-3">
            <a
              href="#contacto"
              className="hidden min-h-11 items-center rounded-lg border border-outline-variant bg-surface px-3 py-2 text-xs font-semibold text-primary transition-colors hover:bg-surface-container-low sm:inline-flex md:hidden"
            >
              Contáctanos
            </a>
            {profile ? (
              <div className="landing-logout">
                <LogoutButton token={profile.csrf_token} />
              </div>
            ) : (
              <Link
                to="/login"
                className="inline-flex min-h-11 items-center gap-1.5 rounded-lg bg-on-surface px-3 py-2 text-xs font-semibold text-on-primary transition-colors hover:bg-primary focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary sm:gap-2 sm:px-5 sm:text-sm"
              >
                <span>Iniciar sesión</span>
                <Icon name="arrow-right" className="hidden size-[18px] sm:block" />
              </Link>
            )}
          </div>
        </div>
      </header>

      <main className="flex flex-1 flex-col">
        <section className="landing-hero-grid scroll-mt-20 border-b border-outline-variant">
          <div className="mx-auto grid max-w-7xl grid-cols-1 items-center gap-10 px-4 py-12 sm:px-6 sm:py-16 lg:grid-cols-12 lg:px-8 lg:py-20">
            <div className="flex flex-col gap-6 lg:col-span-7">
              <div className="inline-flex items-center gap-2 self-start rounded-full bg-primary-container px-3 py-1 text-xs font-semibold text-on-primary-container">
                <Icon name="verified" className="size-4" />
                <span>Diseñado para colegios en Colombia · Calendario 2027</span>
              </div>

              <h1 className="max-w-2xl text-balance text-[28px] font-bold leading-9 tracking-[-0.02em] text-on-surface sm:text-4xl sm:leading-[44px]">
                Gestión escolar e inteligencia académica sin planillas dispersas.
              </h1>

              <p className="max-w-xl text-pretty text-base leading-6 text-on-surface-variant">
                Centraliza la asistencia diaria por bloque, el registro de calificaciones en escala
                1.0 a 5.0, el cierre de periodos y la emisión de boletines oficiales en una sola
                plataforma para rectores, administradores y docentes.
              </p>

              <div className="flex flex-wrap items-center gap-6 border-t border-outline-variant pt-4 text-on-surface-variant">
                <div className="flex items-center gap-2">
                  <Icon name="check-circle" className="size-[18px] text-secondary" />
                  <span className="text-xs font-semibold">Contraste WCAG AA</span>
                </div>
                <div className="flex items-center gap-2">
                  <Icon name="check-circle" className="size-[18px] text-secondary" />
                  <span className="text-xs font-semibold">Multi-sede y jornadas</span>
                </div>
                <div className="flex items-center gap-2">
                  <Icon name="check-circle" className="size-[18px] text-secondary" />
                  <span className="text-xs font-semibold">Auditoría de cierres</span>
                </div>
              </div>
            </div>

            <div className="lg:col-span-5">
              <div className="overflow-hidden rounded-xl border border-outline-variant bg-surface shadow-sm">
                <div className="flex items-center justify-between gap-2 bg-primary px-5 py-4 text-on-primary">
                  <div className="flex items-center gap-2.5">
                    <Icon name="school" className="size-5 shrink-0" />
                    <span className="text-sm font-semibold">Colegio San Rafael · Sede Norte</span>
                  </div>
                  <span className="shrink-0 font-mono text-xs font-medium tracking-[0.02em] text-on-primary/80">
                    P01 · 2027
                  </span>
                </div>

                <div className="flex flex-col gap-4 p-5">
                  <div className="grid grid-cols-2 gap-3">
                    <div className="flex flex-col gap-1 rounded-lg border border-outline-variant bg-surface-container-low p-3.5">
                      <span className="text-[11px] font-medium tracking-[0.02em] text-on-surface-variant">
                        Asistencia hoy
                      </span>
                      <strong className="text-[22px] font-semibold leading-7 tracking-[-0.01em] text-on-surface tabular-nums">
                        94%
                      </strong>
                      <span className="inline-flex items-center gap-1 text-[11px] font-medium text-secondary">
                        <Icon name="trending-up" className="size-3.5" />
                        Jornada Mañana
                      </span>
                    </div>

                    <div className="flex flex-col gap-1 rounded-lg border border-outline-variant bg-surface-container-low p-3.5">
                      <span className="text-[11px] font-medium tracking-[0.02em] text-on-surface-variant">
                        Cumplimiento
                      </span>
                      <strong className="text-[22px] font-semibold leading-7 tracking-[-0.01em] text-on-surface tabular-nums">
                        {formatPercent(0.973)}
                      </strong>
                      <span className="inline-flex items-center gap-1 text-[11px] font-medium text-primary">
                        <Icon name="check-circle" className="size-3.5" />
                        8/10 sesiones
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center justify-between gap-3 rounded-lg border border-outline-variant p-3.5">
                    <div className="flex flex-col">
                      <span className="text-xs font-semibold text-on-surface">
                        Matemáticas · Grupo 6-A
                      </span>
                      <span className="text-sm text-on-surface-variant">
                        18 de 32 estudiantes registrados
                      </span>
                    </div>
                    <span className="inline-flex shrink-0 items-center gap-1 rounded-full bg-tertiary-container px-2.5 py-1 text-[11px] font-medium text-on-tertiary-container">
                      <Icon name="schedule" className="size-3.5" />
                      En curso
                    </span>
                  </div>

                  <Link
                    to={panel}
                    className="inline-flex min-h-11 w-full items-center justify-center gap-2 rounded-lg bg-primary-container px-4 py-2 text-sm font-semibold text-on-primary-container transition-colors hover:bg-surface-container-high focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
                  >
                    <span>Abrir panel de rectoría</span>
                    <Icon name="arrow-right" className="size-[18px]" />
                  </Link>

                  {hasAdminAccess && (
                    <nav
                      aria-label="Accesos de tu sesión"
                      className="flex flex-wrap gap-x-4 gap-y-2 border-t border-outline-variant pt-4 text-xs font-semibold text-primary"
                    >
                      {access?.roles && (
                        <Link to="/admin/roles" className="hover:underline">
                          Roles y permisos
                        </Link>
                      )}
                      {access?.users && (
                        <Link to="/admin/usuarios" className="hover:underline">
                          Gestionar usuarios
                        </Link>
                      )}
                      {access?.assignmentsRead && (
                        <Link to="/admin/asignaciones" className="hover:underline">
                          Gestionar asignaciones
                        </Link>
                      )}
                      {access?.institutionRead && (
                        <Link to="/admin/institucion" className="hover:underline">
                          Configurar institución
                        </Link>
                      )}
                      {canViewSessions && (
                        <Link to="/admin/sesiones" className="hover:underline">
                          Planificar sesiones
                        </Link>
                      )}
                      {canViewReports && (
                        <Link to="/informes" className="hover:underline">
                          Informes académicos
                        </Link>
                      )}
                      {canIssueBulletins && (
                        <Link to="/boletines" className="hover:underline">
                          Emitir boletines
                        </Link>
                      )}
                    </nav>
                  )}

                  <p role="status" className="text-center text-[11px] leading-4 text-outline">
                    Datos sintéticos de demostración · {apiStatus}
                  </p>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section
          id="modulos"
          className="mx-auto flex w-full max-w-7xl scroll-mt-20 flex-col gap-10 px-4 py-16 sm:px-6 lg:px-8"
        >
          <div className="flex max-w-2xl flex-col gap-2">
            <span className="font-mono text-xs font-medium tracking-[0.02em] text-primary">
              OPERACIÓN DIARIA INTEGRADA
            </span>
            <h2 className="text-[28px] font-bold leading-9 tracking-[-0.015em] text-on-surface">
              Cuatro módulos conectados de principio a fin
            </h2>
            <p className="text-base leading-6 text-on-surface-variant">
              Cada registro en el aula actualiza los indicadores de rectoría y prepara el cierre
              oficial sin duplicar trabajo.
            </p>
          </div>

          <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
            {modules.map((module) => (
              <article
                key={module.id}
                id={module.id}
                className="flex scroll-mt-20 flex-col justify-between gap-5 rounded-xl border border-outline-variant bg-surface p-6 shadow-sm"
              >
                <div className="flex flex-col gap-3">
                  <div
                    className={`flex size-11 items-center justify-center rounded-lg ${module.tone}`}
                  >
                    <Icon name={module.icon} className="size-[22px]" />
                  </div>
                  <h3 className="text-lg font-semibold leading-[26px] tracking-[-0.01em] text-on-surface">
                    {module.title}
                  </h3>
                  <p className="text-sm leading-5 text-on-surface-variant">{module.description}</p>
                </div>
                <Link
                  to="/login"
                  className="inline-flex items-center gap-1.5 self-start text-sm font-semibold text-primary hover:underline focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-primary"
                >
                  <span>{module.cta}</span>
                  <Icon name="arrow-right" className="size-[18px]" />
                </Link>
              </article>
            ))}
          </div>
        </section>

        <section id="roles" className="scroll-mt-20 border-y border-outline-variant bg-surface">
          <div className="mx-auto flex max-w-7xl flex-col gap-10 px-4 py-16 sm:px-6 lg:px-8">
            <div className="flex max-w-2xl flex-col gap-2">
              <span className="font-mono text-xs font-medium tracking-[0.02em] text-primary">
                ROLES Y PERMISOS
              </span>
              <h2 className="text-[28px] font-bold leading-9 tracking-[-0.015em] text-on-surface">
                Claridad para cada perfil de tu institución
              </h2>
            </div>

            <div className="grid grid-cols-1 items-stretch gap-6 md:grid-cols-3">
              {profiles.map((item) => (
                <article
                  key={item.title}
                  className="flex flex-col gap-3 rounded-xl border border-outline-variant bg-surface-container-low p-6"
                >
                  <Icon name={item.icon} className="size-6 text-primary" />
                  <h3 className="text-lg font-semibold leading-[26px] tracking-[-0.01em] text-on-surface">
                    {item.title}
                  </h3>
                  <p className="text-sm leading-5 text-on-surface-variant">{item.description}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section
          id="cumplimiento"
          className="mx-auto w-full max-w-7xl scroll-mt-20 px-4 py-16 sm:px-6 lg:px-8"
        >
          <div className="flex flex-col justify-between gap-8 rounded-xl bg-primary p-8 text-on-primary sm:p-12 lg:flex-row lg:items-center">
            <div className="flex max-w-2xl flex-col gap-3">
              <span className="font-mono text-xs font-medium tracking-[0.02em] text-on-primary/80">
                CALENDARIO 2027 · COLEGIO SAN RAFAEL
              </span>
              <h2 className="text-[28px] font-bold leading-9 tracking-[-0.015em] text-on-primary">
                Explora el flujo completo de EduCentral
              </h2>
              <p className="text-base leading-6 text-on-primary/85">
                Recorre las seis pantallas conectadas desde el acceso institucional hasta la emisión
                de boletines y el asistente operativo.
              </p>
            </div>
            <div className="flex shrink-0 flex-wrap items-center gap-3">
              <Link
                to={panel}
                className="inline-flex min-h-11 items-center gap-2 rounded-lg bg-surface px-6 py-3 text-sm font-semibold text-primary transition-colors hover:bg-surface-container-low focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-on-primary"
              >
                <span>Iniciar recorrido</span>
                <Icon name="arrow-right" className="size-[18px]" />
              </Link>
            </div>
          </div>
        </section>
      </main>

      <footer
        id="contacto"
        className="scroll-mt-20 border-t border-outline-variant bg-surface py-8"
      >
        <div className="mx-auto flex max-w-7xl flex-col items-start justify-between gap-4 px-4 sm:flex-row sm:items-center sm:px-6 lg:px-8">
          <div className="flex flex-col gap-1">
            <strong className="text-base font-semibold text-primary">EduCentral</strong>
            <span className="text-sm text-on-surface-variant">
              Plataforma B2B de gestión escolar e inteligencia académica · Colombia
            </span>
            <a
              href="mailto:soporte@educentral.co"
              className="text-xs font-semibold text-primary hover:underline"
            >
              Contacto institucional: soporte@educentral.co
            </a>
          </div>
          <nav
            aria-label="Enlaces del pie"
            className="flex flex-wrap items-center gap-4 text-xs font-semibold text-on-surface-variant"
          >
            <Link to="/login" className="hover:text-primary">
              Login
            </Link>
            <Link to={panel} className="hover:text-primary">
              Panel
            </Link>
            <a href="#asistencia" className="hover:text-primary">
              Asistencia
            </a>
            <a href="#calificaciones" className="hover:text-primary">
              Calificaciones
            </a>
            <a href="#informes" className="hover:text-primary">
              Informes
            </a>
            <a href="#asistente" className="hover:text-primary">
              Asistente
            </a>
          </nav>
        </div>
      </footer>
    </div>
  )
}
