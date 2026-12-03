import { useEffect, useState, type ReactNode } from 'react'
import { ApiError, apiFetch, ensureCsrf } from '../api/client'
import type { User } from '../types'
import { AuthContext } from './authContext'
 
const USE_MOCKS = import.meta.env.VITE_USE_MOCKS === 'true'
 
function readTestUser(): User | null {
  const saved = sessionStorage.getItem('user')
  return saved ? (JSON.parse(saved) as User) : null
}
 
export default function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(() => (USE_MOCKS ? readTestUser() : null))
  const [loading, setLoading] = useState(!USE_MOCKS)
 
  // Beim Start: CSRF-Cookie holen und fragen, ob noch eine Sitzung besteht (GET /api/auth/me/)
  useEffect(() => {
    if (USE_MOCKS) return
    ensureCsrf()
      .then(() => apiFetch<User>('/auth/me/'))
      .then((u) => setUser(u))
      .catch(() => setUser(null))
      .finally(() => setLoading(false))
  }, [])
 
  async function login(username: string, password: string) {
    const name = username.trim()
    if (!name || !password) throw new Error('Bitte Benutzername und Passwort eingeben.')
 
    if (USE_MOCKS) {
      // TEST-LOGIN ohne Backend: nur der Name wird gespeichert, nie das Passwort
      const u: User = { id: 1, username: name, first_name: name, last_name: '', email: '', role: 'student' }
      sessionStorage.setItem('user', JSON.stringify(u))
      setUser(u)
      return
    }
 
    try {
      const u = await apiFetch<User>('/auth/login/', {
        method: 'POST',
        body: JSON.stringify({ username: name, password }),
      })
      setUser(u)
    } catch (err) {
      if (err instanceof ApiError && err.status === 400) throw new Error('Benutzername oder Passwort ist falsch.')
      if (err instanceof ApiError && err.status === 429) throw new Error('Zu viele Versuche. Bitte warte kurz und versuche es dann erneut.')
      throw new Error('Anmeldung gerade nicht möglich. Bitte versuche es später erneut.')
    }
  }
 
  async function logout() {
    if (!USE_MOCKS) await apiFetch<void>('/auth/logout/', { method: 'POST' }).catch(() => undefined)
    sessionStorage.removeItem('user')
    setUser(null)
  }
 
  return <AuthContext.Provider value={{ user, loading, login, logout }}>{children}</AuthContext.Provider>
}
