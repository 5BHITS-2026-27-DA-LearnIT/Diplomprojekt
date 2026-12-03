import type { DueCard, Topic } from '../types'

// Testdaten im Format von Lucas API (VITE_USE_MOCKS=true in .env)
export const MOCK_UNITS: Topic[] = [
  { id: 1, title: 'Datenstrukturen', description: 'Arrays, Listen, Bäume', card_count: 48, due_count: 12 },
  { id: 2, title: 'HTTP & REST', description: 'Methoden, Statuscodes, Ressourcen', card_count: 36, due_count: 9 },
  { id: 3, title: 'SQL Grundlagen', description: 'SELECT, WHERE, JOIN', card_count: 54, due_count: 6 },
]

export const MOCK_DUE: DueCard[] = [
  {
    flashcard: {
      id: 1,
      learning_unit: 1,
      question: 'Was ist der Unterschied zwischen einem Array und einer verketteten Liste?',
      answer: 'Ein Array liegt zusammenhängend im Speicher und erlaubt direkten Zugriff über den Index. Eine verkettete Liste verbindet Knoten über Zeiger: Einfügen ist schnell, der Zugriff dafür langsamer.',
      media: [],
    },
    is_new: false,
    next_review: '2026-12-01T08:00:00Z',
  },
  {
    flashcard: {
      id: 2,
      learning_unit: 2,
      question: 'Welche HTTP-Methode legt in einer REST-API eine neue Ressource an?',
      answer: 'POST',
      media: [],
    },
    is_new: false,
    next_review: '2026-12-01T08:00:00Z',
  },
  {
    flashcard: {
      id: 3,
      learning_unit: 3,
      question: 'Welche Klausel filtert Datensätze, bevor sie gruppiert werden?',
      answer: 'WHERE',
      media: [],
    },
    is_new: true,
    next_review: null,
  },
]