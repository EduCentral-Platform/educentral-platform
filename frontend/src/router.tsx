import { createBrowserRouter, type RouteObject } from 'react-router'

import { Layout } from './components/Layout'
import { NotFoundPage } from './components/NotFoundPage'
import { HomePage } from './features/home/HomePage'

const routes: RouteObject[] = [
  ...[
    '/admin/roles',
    '/admin/roles/nuevo',
    '/admin/roles/:roleId',
    '/admin/roles/:roleId/editar',
  ].map((path) => ({
    path,
    lazy: async () => ({ Component: (await import('./features/roles/RolesPage')).RolesPage }),
  })),
  {
    path: '/admin/configuracion-academica',
    lazy: async () => {
      const { AcademicPage } = await import('./features/academic/AcademicPage')
      return { Component: AcademicPage }
    },
  },
  {
    path: '/docente/sesiones/:sessionId/asistencia/revision',
    lazy: async () => ({
      Component: (await import('./features/attendance/AttendanceReviewPage')).AttendanceReviewPage,
    }),
  },
  {
    path: '/admin/usuarios',
    lazy: async () => {
      const { UsersPage } = await import('./features/users/UsersPage')
      return { Component: UsersPage }
    },
  },
  {
    path: '/admin/institucion',
    lazy: async () => {
      const { OrganizationPage } = await import('./features/organization/OrganizationPage')
      return { Component: OrganizationPage }
    },
  },
  {
    path: '/admin/asignaciones',
    lazy: async () => {
      const { AssignmentsPage } = await import('./features/assignments/AssignmentsPage')
      return { Component: AssignmentsPage }
    },
  },
  {
    path: '/login',
    lazy: async () => {
      const { LoginPage } = await import('./features/login/LoginPage')
      return { Component: LoginPage }
    },
  },
  {
    path: '/',
    element: <HomePage />,
  },
  {
    path: '*',
    element: (
      <Layout>
        <NotFoundPage />
      </Layout>
    ),
  },
]

export const router: ReturnType<typeof createBrowserRouter> = createBrowserRouter(routes)
