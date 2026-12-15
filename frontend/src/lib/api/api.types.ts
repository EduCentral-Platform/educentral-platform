export type HttpMethod = 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE'

export type QueryParamValue = string | number | boolean | undefined

export type ApiRequestOptions<TBody = unknown> = {
  method?: HttpMethod
  body?: TBody
  headers?: HeadersInit
  params?: Record<string, QueryParamValue>
  signal?: AbortSignal
}

export type ApiErrorPayload = {
  code?: string
  message?: string
  details?: unknown
  request_id?: string
  detail?: string
}
