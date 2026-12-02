import { Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Start from './pages/Start'
import Lernen from './pages/Lernen'
import Tests from './pages/Tests'
import Fortschritt from './pages/Fortschritt'
import Profil from './pages/Profil'
 
export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Start />} />
        <Route path="lernen" element={<Lernen />} />
        <Route path="tests" element={<Tests />} />
        <Route path="fortschritt" element={<Fortschritt />} />
        <Route path="profil" element={<Profil />} />
      </Route>
    </Routes>
  )
}
