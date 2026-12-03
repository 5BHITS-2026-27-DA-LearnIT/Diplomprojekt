const BASE = import.meta.env.VITE_API_URL
 
export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}
 
function readCookie(name: string): string | null {
  const match = document.cookie.match(new RegExp('(?:^|; )' + name + '=([^;]*)'))
  const value = match?.[1]
  return value ? decodeURIComponent(value) : null
}
 
// Lucas Endpunkt setzt das Cookie "csrftoken"
export async function ensureCsrf(): Promise<void> {
  await fetch(BASE + '/auth/csrf/', { credentials: 'include' })
}
 
export async function apiFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const method = (init.method ?? 'GET').toUpperCase()
  const headers = new Headers(init.headers)
  if (init.body) headers.set('Content-Type', 'application/json')
 
  // Django verlangt bei POST, PUT, PATCH und DELETE das CSRF-Token im Header.
  // Das Cookie wird jedes Mal neu gelesen, weil Django es beim Login erneuert.
  if (!['GET', 'HEAD', 'OPTIONS'].includes(method)) {
    let token = readCookie('csrftoken')
    if (!token) {
      await ensureCsrf()
      token = readCookie('csrftoken')
    }
    if (token) headers.set('X-CSRFToken', token)
  }
 
  const res = await fetch(BASE + path, { ...init, headers, credentials: 'include' })
  if (!res.ok) throw new ApiError(res.status, `Fehler ${res.status}`)
  if (res.status === 204) return undefined as T
  return (await res.json()) as T
}
