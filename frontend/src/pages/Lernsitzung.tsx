import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { X } from 'lucide-react'
import { useQueryClient } from '@tanstack/react-query'
import Flashcard from '../components/Flashcard'
import { EmptyState, ErrorState, LoadingState } from '../components/states'
import { useDueCards, useRateCard } from '../hooks/useCards'
import { useTitle } from '../hooks/useTitle'
 
export default function Lernsitzung() {
  useTitle('Lernen')
  const [params] = useSearchParams()
  const unitId = Number(params.get('einheit')) || undefined
  const cards = useDueCards(unitId)
  const rate = useRateCard()
  const qc = useQueryClient()
  const [index, setIndex] = useState(0)
 
  if (cards.isPending) return <main className="p-6"><LoadingState text="Karten werden geladen …" /></main>
  if (cards.isError) return <main className="p-6"><ErrorState onRetry={() => cards.refetch()} /></main>
 
  const total = cards.data.length
  const card = cards.data[index]?.flashcard
  if (!card) {
    return (
      <main className="mx-auto max-w-[720px] px-6 py-10">
        <EmptyState title="Heute alles gelernt!" text="Morgen warten neue Karten auf dich.">
          <Link to="/fortschritt" className="text-link text-primary-dark underline">Zum Fortschritt</Link>
          <Link to="/" className="text-link text-primary-dark underline">Zurück zum Start</Link>
        </EmptyState>
      </main>
    )
  }
 
  const cardId = card.id
  const handleRate = (rating: number, responseTimeMs: number) => {
    rate.mutate({ cardId, rating, responseTimeMs })
    if (index + 1 >= total) qc.invalidateQueries({ queryKey: ['cards', 'due'] })
    setIndex((i) => i + 1)
  }
 
  const pct = Math.round((index / total) * 100)
 
  return (
    <div className="min-h-dvh bg-background">
      <header className="flex items-center gap-4 border-b border-track bg-surface px-4 py-4 md:px-10">
        <h1 className="sr-only">Lernsitzung</h1>
        <Link to="/lernen" aria-label="Sitzung beenden" className="grid size-11 place-items-center rounded-xl">
          <X aria-hidden="true" />
        </Link>
        <div className="flex-1">
          <div className="flex justify-between text-body font-semibold">
            <span>Karte {index + 1} von {total}</span>
            <span>{pct} %</span>
          </div>
          <div role="progressbar" aria-label="Fortschritt der Sitzung" aria-valuenow={pct}
               aria-valuemin={0} aria-valuemax={100}
               className="mt-2 h-3 rounded-full border-[1.5px] border-border bg-track">
            <div className="h-full rounded-full bg-primary-bar" style={{ width: `${pct}%` }} />
          </div>
        </div>
      </header>
      <main className="mx-auto w-full max-w-[720px] px-6 py-10">
        <Flashcard key={card.id} card={card} onRate={handleRate} />
      </main>
    </div>
  )
}
