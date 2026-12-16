import { useQuery } from '@tanstack/react-query'
import { readSession } from '../users/users.api'
import { accessFor } from '../users/users.types'

export function useAssignmentsSession() {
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
