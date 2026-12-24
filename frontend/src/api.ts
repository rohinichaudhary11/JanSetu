export function csrfHeaders(headers: Record<string, string> = {}) {
  const token = document.cookie.split('; ').find(value => value.startsWith('nagar_csrf_token='))?.split('=').slice(1).join('=')
  return token ? { ...headers, 'X-CSRF-Token': decodeURIComponent(token) } : headers
}

export function apiOptions(options: RequestInit = {}): RequestInit {
  const incoming = options.headers instanceof Headers
    ? Object.fromEntries(options.headers.entries())
    : Array.isArray(options.headers)
      ? Object.fromEntries(options.headers)
      : options.headers as Record<string, string> | undefined
  return { ...options, credentials: 'include', headers: csrfHeaders(incoming) }
}

export async function apiRequest<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${import.meta.env.VITE_API_URL ?? 'http://localhost:8001/api/v1'}${path}`, apiOptions(options))
  const payload = await response.json().catch(() => null)
  if (!response.ok) {
    const detail = payload?.detail ?? payload?.error?.message ?? `Request failed (${response.status})`
    throw new Error(detail)
  }
  return payload as T
}
