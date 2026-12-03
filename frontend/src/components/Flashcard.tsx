import { useEffect, useRef, useState, type KeyboardEvent } from 'react'
import { RATINGS } from '../constants/ratings'
import type { Card } from '../types'
 
type Props = { card: Card; onRate: (rating: number, responseTimeMs: number) => void }
 
const focus = 'focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink'
 
export default function Flashcard({ card, onRate }: Props) {
  const [flipped, setFlipped] = useState(false)
  const showRef = useRef<HTMLButtonElement>(null)
  const answerRef = useRef<HTMLHeadingElement>(null)
  const startRef = useRef(0)
  const timeRef = useRef(0)
 
  // neue Karte: Zeit starten, Fokus auf "Antwort anzeigen" (Leertaste geht sofort)
  useEffect(() => {
    startRef.current = performance.now()
    showRef.current?.focus()
  }, [])
 
  // nach dem Umdrehen: Fokus auf die Antwort (Screenreader liest sie vor)
  useEffect(() => {
    if (flipped) answerRef.current?.focus()
  }, [flipped])
 
  // Antwortzeit für Lucas Feld response_time_ms (bis zum Aufdecken)
  function reveal() {
    timeRef.current = Math.round(performance.now() - startRef.current)
    setFlipped(true)
  }
 
  // Tastenkürzel nur, solange der Fokus in der Karte ist (WCAG 2.1.4)
  function onKeyDown(e: KeyboardEvent<HTMLDivElement>) {
    if ((e.target as HTMLElement).closest('input, textarea')) return
    if (!flipped && e.key === ' ') {
      e.preventDefault()
      reveal()
      return
    }
    const r = RATINGS.find((x) => x.key === e.key)
    if (flipped && r) onRate(r.value, timeRef.current)
  }
 
  return (
    <div onKeyDown={onKeyDown} className="flex flex-col gap-6">
      <section className="flex min-h-[320px] flex-col gap-3 rounded-3xl border-2 border-ink bg-surface p-6
                          md:min-h-[520px] md:p-10">
        <p className="text-caption text-ink-muted">FRAGE</p>
        <p className={flipped ? 'text-body' : 'text-title'}>{card.question}</p>
        {flipped && (
          <>
            <hr className="border-track" />
            <h2 ref={answerRef} tabIndex={-1} className="text-caption text-primary-dark">ANTWORT</h2>
            <p className="text-heading">{card.answer}</p>
          </>
        )}
      </section>
 
      {!flipped ? (
        <div className="flex flex-col items-center gap-2">
          <button ref={showRef} type="button" onClick={reveal}
                  className={`h-14 w-full max-w-[320px] rounded-xl border border-ink bg-primary font-semibold ${focus}`}>
            Antwort anzeigen
          </button>
          <p className="text-small text-ink-muted">oder Leertaste drücken</p>
        </div>
      ) : (
        <fieldset>
          <legend className="mb-3 w-full text-center text-body font-semibold">Wie gut kanntest du die Antwort?</legend>
          <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
            {RATINGS.map((r) => (
              <button key={r.value} type="button" onClick={() => onRate(r.value, timeRef.current)}
                      className={`flex h-[72px] flex-col items-center justify-center rounded-2xl border-2
                                  border-ink bg-surface hover:bg-primary-light ${focus}`}>
                <span className="font-semibold">{r.label}</span>
                <span className="text-caption text-ink-muted">Taste {r.key}</span>
              </button>
            ))}
          </div>
        </fieldset>
      )}
    </div>
  )
}
