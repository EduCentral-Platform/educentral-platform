import { QueryClient } from '@tanstack/react-query'

import { isApiError } from './api/apiClient'

const NON_RETRYABLE_STATUSES = new Set([401, 403, 404, 409, 422])

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: (failureCount: number, error: Error): boolean => {
        if (isApiError(error) && NON_RETRYABLE_STATUSES.has(error.status)) {
          return false
        }
        return failureCount < 1
      },
      refetchOnWindowFocus: false,
    },
  },
})
