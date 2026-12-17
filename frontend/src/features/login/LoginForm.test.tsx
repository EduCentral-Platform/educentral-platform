// @vitest-environment jsdom
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, cleanup } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Routes, Route } from 'react-router'
import { afterEach, it, expect, vi } from 'vitest'
import { LoginForm } from './LoginForm'

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})
it('bloquea el doble envío, confirma la cookie y navega al directorio', async () => {
  const user = userEvent.setup()
  const id = '11111111-1111-4111-8111-111111111111'
  const profile = {
    user_id: id,
    full_name: 'Demo',
    active_institution_id: id,
    institutions: [{ id, name: 'Demo' }],
    effective_grants: [{ permission_code: 'users.manage', scope: 'institution' }],
    csrf_token: 'x'.repeat(32),
  }
  let finish!: (response: Response) => void
  const pending = new Promise<Response>((resolve) => {
    finish = resolve
  })
  const request = vi
    .fn()
    .mockResolvedValueOnce(Response.json({ csrf_token: 'y'.repeat(32) }))
    .mockReturnValueOnce(pending)
    .mockResolvedValueOnce(Response.json(profile))
  vi.stubGlobal('fetch', request)
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <Routes>
          <Route path="/" element={<LoginForm />} />
          <Route path="/admin/usuarios" element={<p>Directorio</p>} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
  await user.type(screen.getByLabelText('Correo institucional'), 'demo@example.org')
  await user.type(screen.getByLabelText('Contraseña'), 'x{Enter}')
  const button = await screen.findByRole('button', { name: /Ingresando/ })
  expect(button.hasAttribute('disabled')).toBe(true)
  await user.click(button)
  expect(request).toHaveBeenCalledTimes(2)
  finish(Response.json(profile))
  await screen.findByText('Directorio')
  expect(request.mock.calls[2][0]).toBe('/api/v1/auth/me')
})
