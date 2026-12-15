import { useQuery } from '@tanstack/react-query'
import { readSession } from './users.api'
import { accessFor } from './users.types'

export function useUsersSession() {
  const session = useQuery({
    queryKey: ['users-session'],
    queryFn: ({ signal }) => readSession(signal),
    retry: false,
    gcTime: 0,
    refetchOnWindowFocus: true,
  })
  const profile = session.isSuccess ? session.data : undefined
  return { session, profile, access: profile && accessFor(profile) }
}
