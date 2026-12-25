// @vitest-environment jsdom
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router'
import { afterEach, expect, it, vi } from 'vitest'

import { LoginPage } from './LoginPage'

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

it('enlaza el logotipo y el botón temático con la landing', async () => {
  const fetchMock = vi.fn<typeof globalThis.fetch>().mockImplementation((input) => {
    const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
    if (url === '/api/v1/auth/me') {
      return Promise.resolve(Response.json({ code: 'AUTH_REQUIRED' }, { status: 401 }))
    }
    return Promise.reject(new Error(`Solicitud inesperada: ${url}`))
  })
  vi.stubGlobal('fetch', fetchMock)

  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter initialEntries={['/login']}>
        <LoginPage />
      </MemoryRouter>
    </QueryClientProvider>,
  )

  expect(
    screen.getByRole('link', { name: 'EduCentral, ir a la landing' }).getAttribute('href'),
  ).toBe('/')
  expect(screen.getByRole('link', { name: 'Volver a la landing' }).getAttribute('href')).toBe('/')
  await screen.findByRole('button', { name: /Ingresar/ })
})
