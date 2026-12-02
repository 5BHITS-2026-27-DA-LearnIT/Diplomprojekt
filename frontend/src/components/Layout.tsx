import { NavLink, Outlet } from 'react-router-dom'
import { House, Layers, ClipboardCheck, ChartNoAxesColumn, User, type LucideIcon } from 'lucide-react'
 
type NavItem = { to: string; label: string; icon: LucideIcon }
 
const NAV: NavItem[] = [
  { to: '/', label: 'Start', icon: House },
  { to: '/lernen', label: 'Lernen', icon: Layers },
  { to: '/tests', label: 'Tests', icon: ClipboardCheck },
  { to: '/fortschritt', label: 'Fortschritt', icon: ChartNoAxesColumn },
  { to: '/profil', label: 'Profil', icon: User },
]
 
const focus = 'focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink'
 
export default function Layout() {
  return (
    <div className="min-h-dvh md:flex">
      <a href="#inhalt"
         className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-50
                    focus:rounded-xl focus:bg-surface focus:px-4 focus:py-2">
        Zum Inhalt springen
      </a>
 
      {/* Desktop: Seitenleiste (Figma: Desktop/Sidebar) */}
      <aside className="hidden md:sticky md:top-0 md:flex md:h-dvh md:w-56 md:shrink-0 md:flex-col
                        md:justify-between md:border-r md:border-track md:bg-surface md:px-4 md:py-6">
        <div className="flex flex-col gap-6">
          <div className="flex items-center gap-3">
            <span className="grid size-10 place-items-center rounded-xl bg-primary text-caption">LOGO</span>
            <span className="text-body font-semibold">Lernplattform</span>
          </div>
          <nav aria-label="Hauptnavigation" className="flex flex-col gap-1">
            {NAV.map(({ to, label, icon: Icon }) => (
              <NavLink key={to} to={to} end={to === '/'}
                className={({ isActive }) =>
                  `flex h-12 items-center gap-3 rounded-xl px-3 text-body font-semibold ${focus} ` +
                  (isActive ? 'bg-primary-light text-primary-dark' : 'text-ink hover:bg-track')}>
                <Icon aria-hidden="true" size={24} />
                {label}
              </NavLink>
            ))}
          </nav>
        </div>
      </aside>
 
      <main id="inhalt" className="flex-1 pb-28 md:pb-0">
        <div className="mx-auto w-full max-w-[1040px] px-6 py-6 md:py-12">
          <Outlet />
        </div>
      </main>
 
      {/* Mobile: untere Navigation (Figma: Nav/Bar) */}
      <nav aria-label="Hauptnavigation"
           className="fixed inset-x-0 bottom-0 grid h-[86px] grid-cols-5 border-t border-track
                      bg-surface pb-4 md:hidden">
        {NAV.map(({ to, label, icon: Icon }) => (
          <NavLink key={to} to={to} end={to === '/'}
            className={({ isActive }) =>
              `flex flex-col items-center justify-center gap-1 text-caption ${focus} ` +
              (isActive ? 'text-primary-dark' : 'text-ink')}>
            {({ isActive }) => (
              <>
                <span className={`grid h-8 w-16 place-items-center rounded-full ${isActive ? 'bg-primary-light' : ''}`}>
                  <Icon aria-hidden="true" size={24} />
                </span>
                {label}
              </>
            )}
          </NavLink>
        ))}
      </nav>
    </div>
  )
}
