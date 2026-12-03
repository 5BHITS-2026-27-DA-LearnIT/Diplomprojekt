import { useState, type FormEvent } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/useAuth'
import { useTitle } from '../hooks/useTitle'
 
const field = 'h-[52px] rounded-xl border-2 border-border bg-surface px-4 font-normal ' +
              'focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink'
 
export default function Login() {
  useTitle('Anmelden')
  const { login } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
 
  async function onSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const data = new FormData(e.currentTarget)
    setBusy(true)
    setError('')
    try {
      await login(String(data.get('username') ?? ''), String(data.get('password') ?? ''))
      const from = (location.state as { from?: string } | null)?.from ?? '/'
      navigate(from, { replace: true })
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Anmeldung fehlgeschlagen.')
    } finally {
      setBusy(false)
    }
  }
 
  return (
    <div className="grid min-h-dvh lg:grid-cols-2">
      {/* Desktop: Markenbereich wie Figma D01 */}
      <section className="hidden flex-col justify-center gap-6 bg-primary-light p-16 lg:flex">
        <span className="grid size-[72px] place-items-center rounded-2xl bg-primary font-semibold">LOGO</span>
        <div>
          <p className="text-title">Lernplattform</p>
          <p className="text-body text-ink-muted">Softwareentwicklung · HTL Salzburg</p>
        </div>
      </section>
 
      <main className="flex items-center justify-center px-6 py-12">
        <form onSubmit={onSubmit} noValidate className="flex w-full max-w-[400px] flex-col gap-4">
          <h1 className="text-title">Willkommen zurück</h1>
          <p className="text-body text-ink-muted">Melde dich mit deinem Schulkonto an.</p>
          {error && (
            <p role="alert" className="rounded-xl border-2 border-error bg-error-bg p-3 text-small">{error}</p>
          )}
          <label className="flex flex-col gap-2 text-body font-semibold">
            Benutzername
            <input name="username" autoComplete="username" required className={field} />
          </label>
          <label className="flex flex-col gap-2 text-body font-semibold">
            Passwort
            <input name="password" type="password" autoComplete="current-password" required className={field} />
          </label>
          <button type="submit" disabled={busy}
                  className="h-14 rounded-xl border border-ink bg-primary font-semibold disabled:opacity-60
                             focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink">
            {busy ? 'Anmelden …' : 'Anmelden'}
          </button>
          <p className="text-center text-small text-ink-muted">Probleme bei der Anmeldung? Wende dich an die Schul-IT.</p>
        </form>
      </main>
    </div>
  )
}
