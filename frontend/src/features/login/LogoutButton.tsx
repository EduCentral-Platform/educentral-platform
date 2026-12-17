import { useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { useNavigate } from 'react-router'
import { api } from '../../lib/api/apiClient'
import { requiresLogin } from '../users/users.api'

export function LogoutButton({ token }: { token: string }) {
  const client = useQueryClient()
  const navigate = useNavigate()
  const [pending, setPending] = useState(false)
  const [failed, setFailed] = useState(false)

  async function logout() {
    setPending(true)
    setFailed(false)
    try {
      await api.post('/auth/logout', undefined, { headers: { 'X-CSRF-Token': token } })
    } catch (error) {
      if (!requiresLogin(error)) {
        setFailed(true)
        setPending(false)
        return
      }
    }
    client.clear()
    await navigate('/login', { replace: true })
  }

  return (
    <div>
      <button type="button" disabled={pending} onClick={() => void logout()}>
        {pending ? 'Cerrando…' : 'Cerrar sesión'}
      </button>
      {failed && <p role="alert">No se pudo cerrar la sesión. Recarga e inténtalo de nuevo.</p>}
    </div>
  )
}
