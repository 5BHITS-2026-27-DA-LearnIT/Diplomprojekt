import type { components } from './api'
 
// Kurze Namen für Lucas Typen (die Felder stehen in api.d.ts)
export type Card = components['schemas']['Flashcard']
export type DueCard = components['schemas']['DueFlashcard']
export type Topic = components['schemas']['LearningUnit']
export type Media = components['schemas']['Media']
export type User = components['schemas']['User']
export type ReviewRequest = components['schemas']['ReviewRequest']
export type ReviewResult = components['schemas']['ReviewResult']
