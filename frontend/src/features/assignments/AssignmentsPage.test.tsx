// @vitest-environment jsdom
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router'
import { expect, it, vi } from 'vitest'
import { AssignmentsPage } from './AssignmentsPage'

it('carga la página de asignaciones y mantiene la consulta en solo lectura', async () => {
  const id = '11111111-1111-4111-8111-111111111111'
  const session = {
    user_id: id,
    full_name: 'Demo',
    active_institution_id: id,
    institutions: [{ id, name: 'Demo' }],
    csrf_token: 'x'.repeat(32),
    effective_grants: [{ permission_code: 'assignments.read', scope: 'institution' }],
  }
  const request = vi
    .spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(Response.json(session))
    .mockResolvedValueOnce(Response.json({ items: [], total: 0, limit: 50, offset: 0 }))
  const client = new QueryClient()
  try {
    render(
      <QueryClientProvider client={client}>
        <MemoryRouter>
          <AssignmentsPage />
        </MemoryRouter>
      </QueryClientProvider>,
    )
    await screen.findByText('No hay asignaciones para mostrar')
    expect(screen.queryByRole('button', { name: /Asignar docente/ })).toBeNull()
    expect(request).toHaveBeenCalledTimes(2)
  } finally {
    cleanup()
    client.clear()
    request.mockRestore()
  }
})
