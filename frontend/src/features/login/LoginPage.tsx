import type { ReactElement } from 'react'

import { Link, Navigate } from 'react-router'
import { useUsersSession } from '../users/useUsersSession'
import { destination } from './login'
import logo from '../../assets/educentral.svg'
import illustration from '../../assets/academic.svg'
import { LoginForm } from './LoginForm'

import './login.css'

function AcademicPanel(): ReactElement {
  return (
    <aside className="academic-panel">
      <p className="caption whitespace-pre">EDUCENTRAL / GESTIÓN ACADÉMICA</p>
      <h2>
        De la clase
        <br />
        al boletín.
      </h2>
      <img src={illustration} width="632" height="474" alt="" />
      <ol className="caption flex justify-between">
        <li>01 ASISTENCIA</li>
        <li>02 NOTAS</li>
        <li>03 BOLETÍN</li>
      </ol>
    </aside>
  )
}

export function LoginPage(): ReactElement {
  const { profile, session } = useUsersSession()
  if (profile) return <Navigate replace to={destination(profile)} />
  return (
    <main className="login-screen">
      <div className="login-page">
        <section className="login-content">
          <div className="login-header">
            <Link to="/" className="login-brand" aria-label="EduCentral, ir a la landing">
              <img src={logo} width="34" height="34" alt="" />
              <span>EduCentral</span>
            </Link>
            <Link to="/" className="login-home-button">
              <span aria-hidden="true">←</span>
              <span>Volver a la landing</span>
            </Link>
          </div>
          {session.isPending ? <p role="status">Verificando sesión…</p> : <LoginForm />}
        </section>
        <AcademicPanel />
      </div>
    </main>
  )
}
