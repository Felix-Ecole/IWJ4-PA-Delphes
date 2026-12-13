import { ref } from 'vue'

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '/api').replace(/\/$/, '')
const TOKEN_STORAGE_KEY = 'delphes_access_token'

export class ApiError extends Error {
  constructor(message, status, details = null) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.details = details
  }
}

export function isBackendStubError(err) {
  return err instanceof ApiError && (err.status === 501 || err.status === 0 || err.status === 502 || err.status === 503)
}

function buildUrl(endpoint) {
  if (endpoint.startsWith('http://') || endpoint.startsWith('https://')) {
    return endpoint
  }
  if (endpoint.startsWith('/api/')) {
    return endpoint
  }
  const normalized = endpoint.startsWith('/') ? endpoint : `/${endpoint}`
  return `${API_BASE_URL}${normalized}`
}

async function parseErrorMessage(response) {
  try {
    const payload = await response.json()
    if (typeof payload?.detail === 'string') {
      return { message: payload.detail, details: payload }
    }
    if (Array.isArray(payload?.detail)) {
      const joined = payload.detail.map((item) => item.msg || JSON.stringify(item)).join(', ')
      return { message: joined || 'Validation error', details: payload.detail }
    }
    return { message: payload?.message || `HTTP ${response.status}`, details: payload }
  } catch {
    return { message: response.statusText || `HTTP ${response.status}`, details: null }
  }
}

export function useApi() {
  const loading = ref(false)
  const error = ref(null)

  const request = async (method, endpoint, body = undefined, options = {}) => {
    loading.value = true
    error.value = null

    const headers = { ...options.headers }
    const token = options.token || localStorage.getItem(TOKEN_STORAGE_KEY)
    if (token && !headers.Authorization) {
      headers.Authorization = `Bearer ${token}`
    }

    const isFormData = typeof FormData !== 'undefined' && body instanceof FormData
    let serializedBody = body
    if (body !== undefined && !isFormData) {
      headers['Content-Type'] = 'application/json'
      serializedBody = JSON.stringify(body)
    }

    try {
      const fetchOptions = {
        method,
        headers,
        credentials: 'include',
      }
      if (serializedBody !== undefined) {
        fetchOptions.body = serializedBody
      }
      const response = await fetch(buildUrl(endpoint), fetchOptions)

      if (!response.ok) {
        const parsed = await parseErrorMessage(response)
        if (response.status === 401 && !options.skipAuthRedirect) {
          localStorage.removeItem(TOKEN_STORAGE_KEY)
        }
        const apiError = new ApiError(parsed.message, response.status, parsed.details)
        error.value = apiError.message
        throw apiError
      }

      if (response.status === 204) {
        return null
      }

      if (options.responseType === 'blob') {
        return await response.blob()
      }

      return await response.json()
    } catch (err) {
      if (err instanceof ApiError) {
        throw err
      }
      const networkErr = new ApiError(err?.message || 'Network error', 0)
      error.value = networkErr.message
      throw networkErr
    } finally {
      loading.value = false
    }
  }

  const get = (endpoint, options) => request('GET', endpoint, undefined, options)
  const post = (endpoint, data, options) => request('POST', endpoint, data, options)
  const put = (endpoint, data, options) => request('PUT', endpoint, data, options)
  const patch = (endpoint, data, options) => request('PATCH', endpoint, data, options)
  const del = (endpoint, options) => request('DELETE', endpoint, undefined, options)

  const downloadBlob = async (endpoint, filename = 'download') => {
    const blob = await request('GET', endpoint, undefined, { responseType: 'blob' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = filename
    document.body.appendChild(link)
    link.click()
    link.remove()
    URL.revokeObjectURL(url)
  }

  return {
    loading,
    error,
    get,
    post,
    put,
    patch,
    del,
    downloadBlob,
  }
}
