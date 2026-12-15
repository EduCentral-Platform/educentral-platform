import type { ReactElement } from 'react'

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
  return (
    <main className="login-screen">
      <div className="login-page">
        <section className="login-content">
          <header className="flex items-center gap-[9px] text-[21px] font-bold tracking-[-0.03em]">
            <img src={logo} width="34" height="34" alt="" />
            EduCentral
          </header>
          <LoginForm />
        </section>
        <AcademicPanel />
      </div>
    </main>
  )
}
