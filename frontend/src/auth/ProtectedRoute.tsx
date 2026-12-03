import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { LoadingState } from '../components/states'
import { useAuth } from './useAuth'
 
export default function ProtectedRoute() {
  const { user, loading } = useAuth()
  const location = useLocation()
  if (loading) return <main className="p-6"><LoadingState text="Anmeldung wird geprüft …" /></main>
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />
  return <Outlet />
}
