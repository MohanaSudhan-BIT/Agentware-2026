const BASE = import.meta.env.VITE_API_URL || ''

export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${BASE}${path}`, {
    credentials: 'include',
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  })
  if (!response.ok) {
    let message = `Request failed (${response.status})`
    try {
      const data = await response.json()
      message = data.detail || message
    } catch {
      message = response.statusText || message
    }
    raise(message, response.status)
  }
  if (response.status === 204) return {} as T
  return response.json() as Promise<T>
}

function raise(message: string, status: number): never {
  throw new ApiError(status, message)
}

export const api = {
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, body?: unknown) => request<T>(path, { method: 'POST', body: body ? JSON.stringify(body) : undefined }),
  put: <T>(path: string, body?: unknown) => request<T>(path, { method: 'PUT', body: body ? JSON.stringify(body) : undefined }),
  delete: <T>(path: string) => request<T>(path, { method: 'DELETE' }),
  upload: async <T>(path: string, file: File) => {
    const form = new FormData()
    form.append('file', file)
    const response = await fetch(`${BASE}${path}`, { method: 'POST', body: form, credentials: 'include' })
    if (!response.ok) {
      let message = `Upload failed (${response.status})`
      try {
        const data = await response.json()
        message = data.detail || message
      } catch {
        message = response.statusText || message
      }
      throw new ApiError(response.status, message)
    }
    return response.json() as Promise<T>
  },
}

export function downloadJson(filename: string, data: unknown) {
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
  triggerDownload(filename, blob)
}

export function downloadText(filename: string, text: string) {
  triggerDownload(filename, new Blob([text], { type: 'text/plain' }))
}

function triggerDownload(filename: string, blob: Blob) {
  const url = URL.createObjectURL(blob)
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = filename
  anchor.click()
  URL.revokeObjectURL(url)
}

export function downloadUrl(path: string, filename: string) {
  const anchor = document.createElement('a')
  anchor.href = `${BASE}${path}`
  anchor.download = filename
  anchor.click()
}