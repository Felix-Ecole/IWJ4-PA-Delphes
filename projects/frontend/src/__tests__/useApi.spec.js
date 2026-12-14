import { describe, it, expect, vi, beforeEach } from 'vitest'
import { ApiError, buildUrl, useApi } from '../composables/useApi'

describe('useApi', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.restoreAllMocks()
  })

  it('normalizes endpoints under /api', () => {
    expect(buildUrl('/users')).toBe('/api/users')
    expect(buildUrl('dossiers/1/comments')).toBe('/api/dossiers/1/comments')
    expect(buildUrl('/api/health')).toBe('/api/health')
    expect(buildUrl('https://example.com/api/health')).toBe('https://example.com/api/health')
  })

  it('attaches Bearer token and parses JSON response', async () => {
    localStorage.setItem('delphes_access_token', 'jwt-token-123')
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => [{ id: 1, name: 'Test' }],
    })
    vi.stubGlobal('fetch', fetchMock)

    const { get } = useApi()
    const data = await get('/users')

    expect(data).toEqual([{ id: 1, name: 'Test' }])
    expect(fetchMock).toHaveBeenCalledWith(
      '/api/users',
      expect.objectContaining({
        method: 'GET',
        headers: expect.objectContaining({
          Authorization: 'Bearer jwt-token-123',
        }),
      }),
    )
  })

  it('throws ApiError and clears token on 401 without mock fallback', async () => {
    localStorage.setItem('delphes_access_token', 'expired-token')
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: false,
        status: 401,
        json: async () => ({ detail: 'Invalid or expired token' }),
      }),
    )

    const { get } = useApi()
    await expect(get('/users')).rejects.toBeInstanceOf(ApiError)
    expect(localStorage.getItem('delphes_access_token')).toBeNull()
  })
})
