import { Link } from 'react-router-dom'
import { EmptyState, ErrorState, LoadingState } from '../components/states'
import { useLearningUnits } from '../hooks/useCards'
import { useTitle } from '../hooks/useTitle'
 
export default function Lernen() {
  useTitle('Lernen')
  const units = useLearningUnits()
 
  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="text-title">Lernen</h1>
        <Link to="/lernen/sitzung"
              className="grid h-14 place-items-center rounded-xl border border-ink bg-primary px-6 font-semibold">
          Alle fälligen Karten lernen
        </Link>
      </div>
      {units.isPending ? (
        <LoadingState text="Themen werden geladen …" />
      ) : units.isError ? (
        <ErrorState onRetry={() => units.refetch()} />
      ) : units.data.length === 0 ? (
        <EmptyState title="Noch keine Themen" text="Sobald Lerninhalte veröffentlicht sind, erscheinen sie hier." />
      ) : (
        <ul className="grid gap-4 md:grid-cols-2">
          {units.data.map((u) => (
            <li key={u.id}>
              <Link to={`/lernen/sitzung?einheit=${u.id}`}
                    className="flex flex-col gap-2 rounded-2xl border-[1.5px] border-ink bg-surface p-5
                               hover:bg-primary-light focus-visible:outline-2 focus-visible:outline-offset-2
                               focus-visible:outline-ink">
                <span className="text-heading">{u.title}</span>
                <span className="text-small text-ink-muted">{u.card_count} Karten · {u.due_count} fällig</span>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
