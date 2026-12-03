import { Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import ProtectedRoute from './auth/ProtectedRoute'
import Login from './pages/Login'
import Start from './pages/Start'
import Lernen from './pages/Lernen'
import Lernsitzung from './pages/Lernsitzung'
import Tests from './pages/Tests'
import Fortschritt from './pages/Fortschritt'
import Profil from './pages/Profil'
 
export default function App() {
  return (
    <Routes>
      <Route path="login" element={<Login />} />
      <Route element={<ProtectedRoute />}>
        <Route element={<Layout />}>
          <Route index element={<Start />} />
          <Route path="lernen" element={<Lernen />} />
          <Route path="tests" element={<Tests />} />
          <Route path="fortschritt" element={<Fortschritt />} />
          <Route path="profil" element={<Profil />} />
        </Route>
        {/* Fokusmodus ohne Navigation (Figma D04/D05) */}
        <Route path="lernen/sitzung" element={<Lernsitzung />} />
      </Route>
    </Routes>
  )
}
