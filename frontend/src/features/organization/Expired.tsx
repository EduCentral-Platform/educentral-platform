import { useQueryClient } from '@tanstack/react-query'
import { useLayoutEffect } from 'react'
import { Navigate } from 'react-router'

/** Limpia la caché de la sesión vencida y vuelve al acceso. */
export function Expired() {
  const client = useQueryClient()
  useLayoutEffect(() => {
    client.clear()
  }, [client])
  return <Navigate to="/login" replace />
}
