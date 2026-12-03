import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { apiFetch } from '../api/client'
import { MOCK_DUE, MOCK_UNITS } from '../api/mockData'
import type { DueCard, ReviewResult, Topic } from '../types'

const USE_MOCKS = import.meta.env.VITE_USE_MOCKS === 'true'

// GET /api/flashcards/due/ (optional ?learning_unit=ID)
export function useDueCards(unitId?: number) {
  return useQuery({
    queryKey: ['cards', 'due', unitId ?? 'alle'],
    queryFn: () =>
      USE_MOCKS
        ? Promise.resolve(unitId ? MOCK_DUE.filter((d) => d.flashcard.learning_unit === unitId) : MOCK_DUE)
        : apiFetch<DueCard[]>('/flashcards/due/' + (unitId ? `?learning_unit=${unitId}` : '')),
  })
}

// GET /api/learning-units/
export function useLearningUnits() {
  return useQuery({
    queryKey: ['learning-units'],
    queryFn: () => (USE_MOCKS ? Promise.resolve(MOCK_UNITS) : apiFetch<Topic[]>('/learning-units/')),
  })
}

type RateInput = { cardId: number; rating: number; responseTimeMs?: number }

// POST /api/flashcards/{id}/review/ mit { rating (SM-2: 0 bis 5), response_time_ms }
export function useRateCard() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (v: RateInput): Promise<ReviewResult | null> => {
      if (USE_MOCKS) return null
      return apiFetch<ReviewResult>(`/flashcards/${v.cardId}/review/`, {
        method: 'POST',
        body: JSON.stringify({ rating: v.rating, response_time_ms: v.responseTimeMs ?? null }),
      })
    },
    // Themen (due_count) neu laden; die Kartenliste erst am Ende der Sitzung
    onSuccess: () => qc.invalidateQueries({ queryKey: ['learning-units'] }),
  })
}
