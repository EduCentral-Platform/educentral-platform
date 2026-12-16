import type { ApiErrorPayload, ApiRequestOptions, QueryParamValue } from './api.types'

const DEFAULT_API_BASE_URL = '/api/v1'

export const API_BASE_URL: string = import.meta.env.VITE_API_BASE_URL || DEFAULT_API_BASE_URL

export class ApiError extends Error {
  public readonly status: number
  public readonly code: string
  public readonly details: unknown
  public readonly requestId: string | null

  constructor(
    status: number,
    message: string,
    code = 'HTTP_ERROR',
    details: unknown = null,
    requestId: string | null = null,
  ) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.details = details
    this.requestId = requestId
  }
}

export function isApiError(error: unknown): error is ApiError {
  return error instanceof ApiError
}

function buildUrl(path: string, params?: Record<string, QueryParamValue>): string {
  const normalizedBase = API_BASE_URL.replace(/\/+$/, '')
  const normalizedPath = path.startsWith('/') ? path : `/${path}`
  const url = `${normalizedBase}${normalizedPath}`

  if (!params) {
    return url
  }

  const searchParams = new URLSearchParams()

  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined) {
      searchParams.set(key, String(value))
    }
  }

  const queryString = searchParams.toString()
  return queryString ? `${url}?${queryString}` : url
}

async function parseJsonSafely(response: Response): Promise<unknown> {
  const text = await response.text()
  if (!text) {
    return null
  }

  try {
    return JSON.parse(text) as unknown
  } catch {
    return null
  }
}

function toApiError(status: number, statusText: string, payload: unknown): ApiError {
  if (payload && typeof payload === 'object') {
    const errorPayload = payload as ApiErrorPayload
    const message =
      errorPayload.message || errorPayload.detail || statusText || `Error HTTP ${String(status)}`
    const code = errorPayload.code || `HTTP_${String(status)}`
    const details = errorPayload.details ?? null
    const requestId = errorPayload.request_id ?? null

    return new ApiError(status, message, code, details, requestId)
  }

  return new ApiError(
    status,
    statusText || `Error HTTP ${String(status)}`,
    `HTTP_${String(status)}`,
  )
}

export async function apiRequest<TResponse, TBody = unknown>(
  path: string,
  options: ApiRequestOptions<TBody> = {},
): Promise<TResponse> {
  const { method = 'GET', body, headers: customHeaders, params, signal } = options
  const headers = new Headers(customHeaders)
  headers.set('Accept', 'application/json')

  let requestBody: BodyInit | undefined

  if (body instanceof FormData) {
    requestBody = body
  } else if (body !== undefined) {
    if (!headers.has('Content-Type')) {
      headers.set('Content-Type', 'application/json')
    }
    requestBody = JSON.stringify(body)
  }

  const response = await fetch(buildUrl(path, params), {
    method,
    headers,
    body: requestBody,
    credentials: 'include',
    signal,
  })

  if (!response.ok) {
    const errorPayload = await parseJsonSafely(response)
    throw toApiError(response.status, response.statusText, errorPayload)
  }

  if (response.status === 204) {
    return undefined as TResponse
  }

  const data = await parseJsonSafely(response)
  return data as TResponse
}

export const api = {
  get<TResponse>(
    path: string,
    options?: Omit<ApiRequestOptions<never>, 'method' | 'body'>,
  ): Promise<TResponse> {
    return apiRequest<TResponse>(path, { ...options, method: 'GET' })
  },

  post<TResponse, TBody = unknown>(
    path: string,
    body?: TBody,
    options?: Omit<ApiRequestOptions<TBody>, 'method' | 'body'>,
  ): Promise<TResponse> {
    return apiRequest<TResponse, TBody>(path, { ...options, method: 'POST', body })
  },

  put<TResponse, TBody = unknown>(
    path: string,
    body?: TBody,
    options?: Omit<ApiRequestOptions<TBody>, 'method' | 'body'>,
  ): Promise<TResponse> {
    return apiRequest<TResponse, TBody>(path, { ...options, method: 'PUT', body })
  },

  patch<TResponse, TBody = unknown>(
    path: string,
    body?: TBody,
    options?: Omit<ApiRequestOptions<TBody>, 'method' | 'body'>,
  ): Promise<TResponse> {
    return apiRequest<TResponse, TBody>(path, { ...options, method: 'PATCH', body })
  },

  delete<TResponse = void>(
    path: string,
    options?: Omit<ApiRequestOptions<never>, 'method' | 'body'>,
  ): Promise<TResponse> {
    return apiRequest<TResponse>(path, { ...options, method: 'DELETE' })
  },
}
