"""Lernablauf für Lernkarten (Issue #14).

Hier liegt die Fachlogik, die App ``api`` ruft sie nur auf.

Fällig sind für einen Benutzer:
1. Karten mit Wiederholungsstatus, deren ``next_review`` erreicht ist.
2. Neue Karten (noch nie bewertet), höchstens ``NEW_CARDS_PER_DAY`` pro Tag.

Nur Karten aus veröffentlichten Lerninhalten werden berücksichtigt.
"""

from dataclasses import dataclass
from datetime import datetime, time, timedelta

from django.conf import settings
from django.db import transaction
from django.db.models import Count, Exists, Min, OuterRef, Q
from django.utils import timezone

from adaptive import sm2
from content.models import Flashcard, LearningUnit

from .models import CardResult, ReviewState


def new_cards_per_day():
    return getattr(settings, 'NEW_CARDS_PER_DAY', 20)


def published_flashcards():
    return Flashcard.objects.filter(learning_unit__is_published=True)


def _start_of_today(now):
    today = timezone.localtime(now).date()
    return timezone.make_aware(datetime.combine(today, time.min))


def new_cards_started_today(user, now):
    """Anzahl Karten, die der Benutzer heute zum ersten Mal bewertet hat."""
    return (
        CardResult.objects.filter(user=user)
        .values('flashcard')
        .annotate(first=Min('answered_at'))
        .filter(first__gte=_start_of_today(now))
        .count()
    )


def remaining_new_cards(user, now):
    return max(0, new_cards_per_day() - new_cards_started_today(user, now))


def _has_state(user):
    return Exists(ReviewState.objects.filter(user=user, flashcard=OuterRef('pk')))


@dataclass
class DueCard:
    flashcard: Flashcard
    is_new: bool
    next_review: datetime | None


def due_flashcards(user, learning_unit=None, now=None):
    """Fällige Karten: zuerst Wiederholungen (älteste zuerst), dann neue Karten."""
    now = now or timezone.now()
    cards = published_flashcards().select_related('learning_unit')
    if learning_unit is not None:
        cards = cards.filter(learning_unit=learning_unit)

    states = (
        ReviewState.objects.filter(user=user, next_review__lte=now, flashcard__in=cards)
        .select_related('flashcard__learning_unit')
        .order_by('next_review', 'id')
    )
    due = [DueCard(s.flashcard, False, s.next_review) for s in states]

    new_cards = (
        cards.exclude(_has_state(user))
        .order_by('learning_unit__position', 'learning_unit_id', 'position', 'id')
        [:remaining_new_cards(user, now)]
    )
    due += [DueCard(card, True, None) for card in new_cards]
    return due


def learning_units_with_counts(user, now=None, pk=None):
    """Veröffentlichte Lerninhalte (Liste) mit ``card_count`` und ``due_count``.

    ``due_count`` = fällige Wiederholungen + neue Karten des Inhalts, wobei
    die neuen Karten durch das verbleibende Tageslimit begrenzt sind.
    Mit ``pk`` nur dieser eine Lerninhalt (leere Liste, wenn nicht vorhanden).
    """
    now = now or timezone.now()
    units = LearningUnit.objects.filter(is_published=True)
    if pk is not None:
        units = units.filter(pk=pk)
    units = units.annotate(
        card_count=Count('flashcards', distinct=True),
        reviews_due=Count(
            'flashcards__review_states',
            filter=Q(flashcards__review_states__user=user,
                     flashcards__review_states__next_review__lte=now),
            distinct=True,
        ),
        reviewed=Count(
            'flashcards__review_states',
            filter=Q(flashcards__review_states__user=user),
            distinct=True,
        ),
    ).order_by('position', 'id')
    remaining = remaining_new_cards(user, now)
    units = list(units)
    for unit in units:
        new = unit.card_count - unit.reviewed
        unit.due_count = unit.reviews_due + min(new, remaining)
    return units


@transaction.atomic
def record_card_review(user, flashcard, rating, response_time_ms=None, now=None):
    """Speichert eine Bewertung und plant die nächste Wiederholung.

    Ablauf aus der VFA: Lernergebnis speichern, mit SM-2 den neuen Zustand
    berechnen, Wiederholungsstatus speichern, alles in einer Transaktion.
    """
    now = now or timezone.now()
    CardResult.objects.create(
        user=user, flashcard=flashcard, rating=rating,
        response_time_ms=response_time_ms, answered_at=now,
    )
    state = (
        ReviewState.objects.select_for_update()
        .filter(user=user, flashcard=flashcard).first()
    )
    old = sm2.SM2State.from_params(state.params if state else None)
    new = sm2.review(old, rating)
    values = {
        'last_review': now,
        'next_review': now + timedelta(days=new.interval),
        'algorithm': sm2.ALGORITHM,
        'params': new.to_params(),
    }
    if state is None:
        state = ReviewState.objects.create(user=user, flashcard=flashcard, **values)
    else:
        for field, value in values.items():
            setattr(state, field, value)
        state.save(update_fields=list(values))
    return state
