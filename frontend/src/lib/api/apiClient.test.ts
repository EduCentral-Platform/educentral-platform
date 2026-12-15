import { afterEach, describe, expect, it, vi } from 'vitest'

import { ApiError, api, isApiError } from './apiClient'

describe('apiClient', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('performs a GET request with query params and credentials', async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ status: 'ok' }), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      }),
    )
    vi.stubGlobal('fetch', fetchMock)

    const result = await api.get<{ status: string }>('/health', {
      params: { page: 1, empty: undefined },
    })

    expect(result).toEqual({ status: 'ok' })
    expect(fetchMock).toHaveBeenCalledTimes(1)

    const [url, init] = fetchMock.mock.calls[0] as [string, RequestInit]
    expect(url).toBe('/api/v1/health?page=1')
    expect(init.method).toBe('GET')
    expect(init.credentials).toBe('include')
  })

  it('sends JSON body on POST requests', async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ id: '123' }), {
        status: 201,
        headers: { 'Content-Type': 'application/json' },
      }),
    )
    vi.stubGlobal('fetch', fetchMock)

    const result = await api.post<{ id: string }, { name: string }>('/students', { name: 'Ana' })

    expect(result).toEqual({ id: '123' })
    const [url, init] = fetchMock.mock.calls[0] as [string, RequestInit]
    expect(url).toBe('/api/v1/students')
    expect(init.method).toBe('POST')
    expect(init.body).toBe(JSON.stringify({ name: 'Ana' }))
    expect(new Headers(init.headers).get('Content-Type')).toBe('application/json')
  })

  it('returns undefined on 204 No Content', async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(null, { status: 204 }))
    vi.stubGlobal('fetch', fetchMock)

    const result = await api.delete('/sessions/current')

    expect(result).toBeUndefined()
  })

  it('throws ApiError with standard EduCentral payload', async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(
        JSON.stringify({
          code: 'UNAUTHORIZED',
          message: 'Sesión expirada',
          details: { reason: 'expired' },
          request_id: 'req-001',
        }),
        { status: 401, headers: { 'Content-Type': 'application/json' } },
      ),
    )
    vi.stubGlobal('fetch', fetchMock)

    try {
      await api.get('/me')
      expect.unreachable('Expected ApiError to be thrown')
    } catch (error: unknown) {
      expect(isApiError(error)).toBe(true)
      const apiError = error as ApiError
      expect(apiError.status).toBe(401)
      expect(apiError.code).toBe('UNAUTHORIZED')
      expect(apiError.message).toBe('Sesión expirada')
      expect(apiError.details).toEqual({ reason: 'expired' })
      expect(apiError.requestId).toBe('req-001')
    }
  })

  it('falls back to FastAPI detail field on HTTP errors', async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ detail: 'PostgreSQL no disponible' }), {
        status: 503,
        headers: { 'Content-Type': 'application/json' },
      }),
    )
    vi.stubGlobal('fetch', fetchMock)

    await expect(api.get('/health')).rejects.toMatchObject({
      name: 'ApiError',
      status: 503,
      code: 'HTTP_503',
      message: 'PostgreSQL no disponible',
    })
  })
})
