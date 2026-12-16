import { type UseQueryResult, useQuery } from '@tanstack/react-query'

import type { ApiError } from '../../lib/api/apiClient'
import { getHealth } from './home.api'
import type { Health } from './home.types'

export function useHealthQuery(): UseQueryResult<Health, ApiError> {
  return useQuery<Health, ApiError>({
    queryKey: ['health'],
    queryFn: ({ signal }) => getHealth(signal),
    retry: false,
  })
}
