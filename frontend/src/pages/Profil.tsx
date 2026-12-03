import { useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/useAuth'
import { useTitle } from '../hooks/useTitle'
 
export default function Profil() {
  useTitle('Profil')
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const name = user ? [user.first_name, user.last_name].join(' ').trim() || user.username : ''
 
  async function abmelden() {
    await logout()
    navigate('/login', { replace: true })
  }
 
  return (
    <div className="flex flex-wrap items-center justify-between gap-4">
      <h1 className="text-title">{name}</h1>
      <button type="button" onClick={abmelden} className="text-link text-primary-dark underline">
        Abmelden
      </button>
    </div>
  )
}
