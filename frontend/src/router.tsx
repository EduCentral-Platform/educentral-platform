import { createBrowserRouter, type RouteObject } from 'react-router'

import { Layout } from './components/Layout'
import { NotFoundPage } from './components/NotFoundPage'
import { HomePage } from './features/home/HomePage'

const routes: RouteObject[] = [
  {
    path: '/admin/configuracion-academica',
    lazy: async () => ({
      Component: (await import('./features/academic/AcademicPage')).AcademicPage,
    }),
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
    element: <Layout />,
    children: [
      { index: true, element: <HomePage /> },
      { path: '*', element: <NotFoundPage /> },
    ],
  },
]

export const router: ReturnType<typeof createBrowserRouter> = createBrowserRouter(routes)
