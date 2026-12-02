"""Lernergebnisse, Wiederholungsstatus und Wissensstand (DB-Prototyp v2, App progress).

Benutzerbezogene Daten verwenden RESTRICT: Ein Benutzer mit Lerndaten kann
nicht gelöscht werden, bis geklärt ist, ob gelöscht oder anonymisiert wird
(Protokoll #4, Frage an die Betreuer in #7).

Lernergebnisse werden nach dem Speichern nicht mehr verändert. Der
Lernfortschritt wird daraus berechnet und nicht gespeichert.
"""

from django.conf import settings
from django.db import models
from django.utils import timezone

from assessments.models import Attempt, Task
from content.models import Flashcard, LearningUnit

User = settings.AUTH_USER_MODEL


class CardResult(models.Model):
    """Eine Bewertung einer Lernkarte. Skala SM-2: 0 bis 5 (Protokoll #3)."""

    RATING_MIN = 0
    RATING_MAX = 5

    user = models.ForeignKey(
        User, on_delete=models.RESTRICT, related_name='card_results', verbose_name='Benutzer',
    )
    flashcard = models.ForeignKey(
        Flashcard, on_delete=models.RESTRICT, related_name='results', verbose_name='Lernkarte',
    )
    answered_at = models.DateTimeField('beantwortet am', default=timezone.now)
    rating = models.PositiveSmallIntegerField('Bewertung')
    response_time_ms = models.PositiveIntegerField('Antwortzeit (ms)', null=True, blank=True)

    class Meta:
        db_table = 'progress_card_result'
        verbose_name = 'Ergebnis Lernkarte'
        verbose_name_plural = 'Ergebnisse Lernkarten'
        indexes = [
            models.Index(fields=['user', 'answered_at'], name='idx_card_result_user_time'),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(rating__gte=0, rating__lte=5),
                name='progress_card_result_rating_0_5',
            ),
        ]


class TaskResult(models.Model):
    """Antwort auf eine Testaufgabe, mit der Antwort des Schülers als JSON."""

    user = models.ForeignKey(
        User, on_delete=models.RESTRICT, related_name='task_results', verbose_name='Benutzer',
    )
    task = models.ForeignKey(
        Task, on_delete=models.RESTRICT, related_name='results', verbose_name='Testaufgabe',
    )
    attempt = models.ForeignKey(
        Attempt, on_delete=models.RESTRICT, null=True, blank=True, related_name='results',
        verbose_name='Testversuch',
    )
    answered_at = models.DateTimeField('beantwortet am', default=timezone.now)
    answer = models.JSONField('Antwort', null=True, blank=True)
    is_correct = models.BooleanField('richtig', null=True, blank=True)
    response_time_ms = models.PositiveIntegerField('Antwortzeit (ms)', null=True, blank=True)

    class Meta:
        db_table = 'progress_task_result'
        verbose_name = 'Ergebnis Testaufgabe'
        verbose_name_plural = 'Ergebnisse Testaufgaben'
        indexes = [
            models.Index(fields=['user', 'answered_at'], name='idx_task_result_user_time'),
        ]


class ReviewState(models.Model):
    """Planungszustand einer Lernkarte für einen Benutzer (nur Lernkarten, Protokoll #4)."""

    user = models.ForeignKey(
        User, on_delete=models.RESTRICT, related_name='review_states', verbose_name='Benutzer',
    )
    flashcard = models.ForeignKey(
        Flashcard, on_delete=models.RESTRICT, related_name='review_states',
        verbose_name='Lernkarte',
    )
    last_review = models.DateTimeField('letzte Wiederholung', null=True, blank=True)
    next_review = models.DateTimeField('nächste Wiederholung')
    algorithm = models.CharField(
        'Verfahren', max_length=30, help_text='Name und Version, z. B. „sm2“.',
    )
    params = models.JSONField('Parameter', default=dict)

    class Meta:
        db_table = 'progress_review_state'
        verbose_name = 'Wiederholungsstatus'
        verbose_name_plural = 'Wiederholungsstatus'
        indexes = [
            models.Index(fields=['user', 'next_review'], name='idx_review_due'),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'flashcard'], name='progress_review_state_unique_user_card',
            ),
        ]


class CardBookmark(models.Model):
    """Vom Benutzer markierte Lernkarte („Markieren“ in Figma)."""

    user = models.ForeignKey(
        User, on_delete=models.RESTRICT, related_name='card_bookmarks', verbose_name='Benutzer',
    )
    flashcard = models.ForeignKey(
        Flashcard, on_delete=models.CASCADE, related_name='bookmarks', verbose_name='Lernkarte',
    )
    created_at = models.DateTimeField('markiert am', auto_now_add=True)

    class Meta:
        db_table = 'progress_card_bookmark'
        verbose_name = 'markierte Lernkarte'
        verbose_name_plural = 'markierte Lernkarten'
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'flashcard'], name='progress_card_bookmark_unique_user_card',
            ),
        ]


class KnowledgeState(models.Model):
    """Geschätzte Fähigkeit eines Benutzers je Lerninhalt (Elo, theta)."""

    user = models.ForeignKey(
        User, on_delete=models.RESTRICT, related_name='knowledge_states', verbose_name='Benutzer',
    )
    learning_unit = models.ForeignKey(
        LearningUnit, on_delete=models.RESTRICT, related_name='knowledge_states',
        verbose_name='Lerninhalt',
    )
    ability = models.FloatField('Fähigkeit (theta)', default=0)
    answer_count = models.PositiveIntegerField('Anzahl Antworten', default=0)
    updated_at = models.DateTimeField('aktualisiert am', auto_now=True)

    class Meta:
        db_table = 'progress_knowledge_state'
        verbose_name = 'Wissensstand'
        verbose_name_plural = 'Wissensstände'
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'learning_unit'], name='progress_knowledge_state_unique',
            ),
        ]


class TaskDifficulty(models.Model):
    """Geschätzte Schwierigkeit einer Testaufgabe (Elo, delta)."""

    task = models.OneToOneField(
        Task, on_delete=models.RESTRICT, related_name='difficulty', verbose_name='Testaufgabe',
    )
    difficulty = models.FloatField('Schwierigkeit (delta)', default=0)
    answer_count = models.PositiveIntegerField('Anzahl Antworten', default=0)

    class Meta:
        db_table = 'progress_task_difficulty'
        verbose_name = 'Aufgabenschwierigkeit'
        verbose_name_plural = 'Aufgabenschwierigkeiten'
