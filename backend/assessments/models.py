"""Tests, Testaufgaben und Testversuche (DB-Prototyp v2, App assessments)."""

from django.conf import settings
from django.db import models
from django.utils import timezone

from content.models import LearningUnit


class Test(models.Model):
    learning_unit = models.ForeignKey(
        LearningUnit, on_delete=models.RESTRICT, related_name='tests', verbose_name='Lerninhalt',
    )
    title = models.CharField('Titel', max_length=200)
    time_limit_min = models.PositiveIntegerField('Zeitlimit (Minuten)', null=True, blank=True)
    is_published = models.BooleanField('veröffentlicht', default=False)

    class Meta:
        db_table = 'assessments_test'
        verbose_name = 'Test'
        verbose_name_plural = 'Tests'
        constraints = [
            models.CheckConstraint(
                condition=models.Q(time_limit_min__isnull=True) | models.Q(time_limit_min__gt=0),
                name='assessments_test_time_limit_positive',
            ),
        ]

    def __str__(self):
        return self.title


class Task(models.Model):
    """Testaufgabe. ``solution`` ist JSON, der Aufbau hängt von ``type`` ab."""

    class Type(models.TextChoices):
        MULTIPLE_CHOICE = 'multiple_choice', 'Multiple Choice'
        CLOZE = 'cloze', 'Lückentext'
        FREE_TEXT = 'free_text', 'Freitext'

    test = models.ForeignKey(
        Test, on_delete=models.RESTRICT, related_name='tasks', verbose_name='Test',
    )
    type = models.CharField('Typ', max_length=20, choices=Type.choices)
    question = models.TextField('Frage')
    hint = models.TextField('Tipp', null=True, blank=True)
    solution = models.JSONField('Lösung')
    points = models.PositiveIntegerField('Punkte', default=1)
    position = models.IntegerField('Position', default=0)

    class Meta:
        db_table = 'assessments_task'
        ordering = ['position', 'id']
        verbose_name = 'Testaufgabe'
        verbose_name_plural = 'Testaufgaben'
        constraints = [
            models.CheckConstraint(
                condition=models.Q(type__in=['multiple_choice', 'cloze', 'free_text']),
                name='assessments_task_type_valid',
            ),
        ]

    def __str__(self):
        return self.question[:60]


class TaskMedia(models.Model):
    task = models.ForeignKey(
        Task, on_delete=models.CASCADE, related_name='media', verbose_name='Testaufgabe',
    )
    file = models.FileField('Datei', upload_to='tasks/')
    mime_type = models.CharField('MIME-Typ', max_length=100)

    class Meta:
        db_table = 'assessments_task_media'
        verbose_name = 'Medium zur Testaufgabe'
        verbose_name_plural = 'Medien zu Testaufgaben'

    def __str__(self):
        return self.file.name


class Attempt(models.Model):
    """Ein Durchlauf eines Tests durch einen Benutzer."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.RESTRICT, related_name='attempts',
        verbose_name='Benutzer',
    )
    test = models.ForeignKey(
        Test, on_delete=models.RESTRICT, related_name='attempts', verbose_name='Test',
    )
    started_at = models.DateTimeField('begonnen am', default=timezone.now)
    finished_at = models.DateTimeField('beendet am', null=True, blank=True)
    score = models.PositiveIntegerField('Punkte', default=0)
    max_score = models.PositiveIntegerField('maximale Punkte', default=0)

    class Meta:
        db_table = 'assessments_attempt'
        verbose_name = 'Testversuch'
        verbose_name_plural = 'Testversuche'
        constraints = [
            models.CheckConstraint(
                condition=models.Q(score__lte=models.F('max_score')) | models.Q(max_score=0),
                name='assessments_attempt_score_lte_max',
            ),
        ]

    def __str__(self):
        return f'{self.user} – {self.test}'
