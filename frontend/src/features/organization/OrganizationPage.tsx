import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import { Link } from 'react-router'
import { isApiError } from '../../lib/api/apiClient'
import logo from '../../assets/educentral.svg'
import { LogoutButton } from '../login/LogoutButton'
import { useUsersSession } from '../users/useUsersSession'
import type { Session } from '../users/users.types'
import { CampusesSection } from './CampusesSection'
import { Expired } from './Expired'
import { InstitutionForm } from './InstitutionForm'
import { LogoForm } from './LogoForm'
import {
  listCampuses,
  getInstitution,
  organizationErrorText,
  organizationKeys,
  requiresLogin,
} from './organization.api'
import { ShiftsSection } from './ShiftsSection'
import '../users/users.css'
import './organization.css'

type InstitutionSummary = { id: string; name: string }

function Notice({
  title,
  description,
  retry,
}: {
  title: string
  description: string
  retry?: () => void
}) {
  return (
    <section className="directory-notice">
      <svg
        width="56"
        height="56"
        viewBox="0 0 56 56"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.6"
        aria-hidden="true"
      >
        <rect x="10" y="6" width="37" height="44" rx="5" />
        <path d="M6 16h9M6 28h9M6 40h9M20 39a10 10 0 0 1 20 0" />
        <circle cx="30" cy="20" r="5.5" />
      </svg>
      <div role="status">
        <h2>{title}</h2>
        <p>{description}</p>
      </div>
      {retry && (
        <button type="button" className="outline-action" onClick={retry}>
          Reintentar
        </button>
      )}
    </section>
  )
}

function Workspace({
  profile,
  institution,
  canManage,
}: {
  profile: Session
  institution: InstitutionSummary
  canManage: boolean
}) {
  const keys = organizationKeys(profile.user_id, institution.id)
  const [selectedCampusId, setSelectedCampusId] = useState('')
  const [notice, setNotice] = useState('')
  const [expired, setExpired] = useState(false)
  const institutionQuery = useQuery({
    queryKey: keys.institution,
    queryFn: ({ signal }) => getInstitution(signal),
    retry: false,
    gcTime: 0,
  })
  const campusesQuery = useQuery({
    queryKey: keys.campuses,
    queryFn: ({ signal }) => listCampuses(signal),
    retry: false,
    gcTime: 0,
  })

  if (expired || requiresLogin(institutionQuery.error) || requiresLogin(campusesQuery.error))
    return <Expired />

  if (institutionQuery.isError)
    return (
      <Notice
        title={
          isApiError(institutionQuery.error) && institutionQuery.error.status === 403
            ? 'Acceso restringido'
            : 'No se pudo cargar la configuración institucional'
        }
        description={organizationErrorText(institutionQuery.error)}
        retry={() => void institutionQuery.refetch()}
      />
    )

  if (!institutionQuery.data) return <p role="status">Cargando configuración institucional…</p>

  const institutionData = institutionQuery.data
  const campuses = campusesQuery.data?.items ?? []
  const selectedCampus =
    campuses.find((campus) => campus.id === selectedCampusId) ??
    campuses.find((campus) => campus.status === 'active') ??
    campuses[0]

  return (
    <>
      {notice && (
        <p className="notice-success org-notice" role="status">
          {notice}
        </p>
      )}
      <div className="org-top-grid">
        <InstitutionForm
          userId={profile.user_id}
          institutionId={institution.id}
          institution={institutionData}
          token={profile.csrf_token}
          canManage={canManage}
          onSaved={(message) => setNotice(message)}
          onExpired={() => setExpired(true)}
        />
        <LogoForm
          userId={profile.user_id}
          institutionId={institution.id}
          institution={institutionData}
          token={profile.csrf_token}
          canManage={canManage}
          onSaved={(message) => setNotice(message)}
          onExpired={() => setExpired(true)}
        />
      </div>
      <CampusesSection
        userId={profile.user_id}
        institutionId={institution.id}
        token={profile.csrf_token}
        canManage={canManage}
        campuses={campusesQuery.data?.items}
        loading={campusesQuery.isPending}
        error={campusesQuery.error}
        retry={() => void campusesQuery.refetch()}
        selectedCampusId={selectedCampus?.id ?? ''}
        onSelectCampus={setSelectedCampusId}
        notify={(message) => setNotice(message)}
        onExpired={() => setExpired(true)}
      />
      {campusesQuery.isSuccess && selectedCampus && (
        <ShiftsSection
          key={selectedCampus.id}
          userId={profile.user_id}
          institutionId={institution.id}
          token={profile.csrf_token}
          canManage={canManage}
          campuses={campuses}
          campus={selectedCampus}
          onSelectCampus={setSelectedCampusId}
          notify={(message) => setNotice(message)}
          onExpired={() => setExpired(true)}
        />
      )}
    </>
  )
}

export function OrganizationPage() {
  const { session, profile, access } = useUsersSession()
  const institution = access?.institution
  if (requiresLogin(session.error)) return <Expired />
  const forbidden = isApiError(session.error) && session.error.status === 403
  const canRead = Boolean(access?.institutionRead)
  const canManage = Boolean(access?.institutionManage)

  return (
    <div className="users-screen org-screen">
      <header>
        <div>
          <Link className="brand" to="/">
            <img src={logo} width="34" height="34" alt="" />
            EduCentral
          </Link>
          <nav aria-label="Administración">
            <Link to="/">Inicio</Link>
            {access?.users && <Link to="/admin/usuarios">Usuarios</Link>}
            {access?.roles && <Link to="/admin/roles">Roles</Link>}
            {access?.assignmentsRead && <Link to="/admin/asignaciones">Asignaciones</Link>}
            {canRead && (
              <Link to="/admin/institucion" aria-current="page">
                Institución
              </Link>
            )}
          </nav>
          {profile && (
            <>
              <span className="profile">{profile.full_name}</span>
              <LogoutButton token={profile.csrf_token} />
            </>
          )}
        </div>
      </header>
      <main>
        <div className="eyebrow">Administración</div>
        <h1>
          Institución<span>.</span>
        </h1>
        <p>Configura la identidad, el logo, las sedes y las jornadas de la institución activa.</p>
        <div className="institution">
          <span className="eyebrow">Institución activa</span>
          <strong>
            {institution?.name ??
              (session.isPending ? 'Consultando…' : profile ? 'Sin seleccionar' : 'Sin confirmar')}
          </strong>
        </div>
        {session.isPending ? (
          <p role="status">Verificando acceso…</p>
        ) : session.isError ? (
          <Notice
            title={forbidden ? 'Acceso restringido' : 'No se pudo verificar el acceso'}
            description={organizationErrorText(session.error)}
            retry={() => void session.refetch()}
          />
        ) : !profile || !institution ? (
          <Notice
            title="Sin institución activa"
            description="Necesitas una membresía activa para consultar la configuración institucional."
          />
        ) : !canRead ? (
          <Notice
            title="Acceso restringido"
            description="No tienes permiso para consultar la configuración institucional en esta institución."
          />
        ) : (
          <Workspace
            key={profile.user_id + institution.id}
            profile={profile}
            institution={institution}
            canManage={canManage}
          />
        )}
      </main>
    </div>
  )
}
