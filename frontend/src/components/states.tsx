import type { ReactNode } from 'react'
 
export function LoadingState({ text }: { text: string }) {
  return (
    <div aria-busy="true">
      <p aria-live="polite" className="text-small text-ink-muted">{text}</p>
      <div className="mt-3 grid gap-3 md:grid-cols-2">
        {[0, 1, 2, 3].map((i) => (
          <div key={i} className="h-24 animate-pulse rounded-2xl border-[1.5px] border-track bg-surface
                                  motion-reduce:animate-none" />
        ))}
      </div>
    </div>
  )
}
 
export function ErrorState({ onRetry }: { onRetry: () => void }) {
  return (
    <div role="alert" className="flex flex-col gap-3 rounded-2xl border-2 border-error bg-error-bg p-4
                                 md:flex-row md:items-center md:p-6">
      <div className="flex-1">
        <p className="text-body font-semibold">Daten konnten nicht geladen werden.</p>
        <p className="text-small">Prüfe deine Internetverbindung und versuche es erneut.</p>
      </div>
      <button type="button" onClick={onRetry}
              className="h-14 rounded-xl border-2 border-ink bg-surface px-6 font-semibold">
        Erneut versuchen
      </button>
    </div>
  )
}
 
export function EmptyState({ title, text, children }: { title: string; text: string; children?: ReactNode }) {
  return (
    <div className="flex flex-col items-center gap-4 rounded-3xl border-[1.5px] border-ink bg-surface
                    px-6 py-10 text-center">
      <h2 className="text-heading">{title}</h2>
      <p className="text-body text-ink-muted">{text}</p>
      {children}
    </div>
  )
}
