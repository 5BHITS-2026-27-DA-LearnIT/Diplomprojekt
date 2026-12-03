import { Link } from 'react-router-dom'
import { useAuth } from '../auth/useAuth'
import { ErrorState, LoadingState } from '../components/states'
import { useDueCards } from '../hooks/useCards'
import { useTitle } from '../hooks/useTitle'
 
export default function Start() {
  useTitle('Start')
  const { user } = useAuth()
  const cards = useDueCards()
 
  return (
    <div className="flex flex-col gap-6">
      <div>
        <p className="text-small text-ink-muted">Guten Morgen</p>
        <h1 className="text-title">Hallo, {user?.first_name || user?.username}</h1>
      </div>
      {cards.isPending ? (
        <LoadingState text="Karten werden geladen …" />
      ) : cards.isError ? (
        <ErrorState onRetry={() => cards.refetch()} />
      ) : (
        <section aria-labelledby="faellig"
                 className="flex flex-col gap-2 rounded-3xl border border-ink bg-primary p-6 md:p-8">
          <p className="text-caption">HEUTE FÄLLIG</p>
          <h2 id="faellig" className="text-title">{cards.data.length} Karten warten</h2>
          <Link to="/lernen/sitzung"
                className="mt-4 grid h-14 w-full place-items-center rounded-xl bg-ink font-semibold text-surface md:w-60">
            Weiterlernen
          </Link>
        </section>
      )}
    </div>
  )
}
