import { api } from '../../lib/api/apiClient'
import type { Health } from './home.types'

export function getHealth(signal?: AbortSignal): Promise<Health> {
  return api.get<Health>('/health', { signal })
}
