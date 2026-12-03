"""Lerninhalte und Lernkarten (DB-Prototyp v2, App content)."""

from django.conf import settings
from django.db import models


class LearningUnit(models.Model):
    """Lerninhalt, z. B. ein Thema wie „Datenstrukturen“."""

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='created_learning_units', verbose_name='erstellt von',
    )
    title = models.CharField('Titel', max_length=200)
    description = models.TextField('Beschreibung', blank=True, default='')
    position = models.IntegerField('Position', default=0)
    is_published = models.BooleanField('veröffentlicht', default=False)
    import_key = models.CharField(
        'Import-Schlüssel', max_length=100, unique=True, null=True, blank=True,
    )
    created_at = models.DateTimeField('erstellt am', auto_now_add=True)

    class Meta:
        db_table = 'content_learning_unit'
        ordering = ['position', 'id']
        verbose_name = 'Lerninhalt'
        verbose_name_plural = 'Lerninhalte'

    def __str__(self):
        return self.title


class Flashcard(models.Model):
    """Lernkarte mit Frage (Vorderseite) und Antwort (Rückseite)."""

    learning_unit = models.ForeignKey(
        LearningUnit, on_delete=models.CASCADE, related_name='flashcards',
        verbose_name='Lerninhalt',
    )
    question = models.TextField('Frage')
    answer = models.TextField('Antwort')
    position = models.IntegerField('Position', default=0)
    import_key = models.CharField('Import-Schlüssel', max_length=100, null=True, blank=True)

    class Meta:
        db_table = 'content_flashcard'
        ordering = ['position', 'id']
        verbose_name = 'Lernkarte'
        verbose_name_plural = 'Lernkarten'
        constraints = [
            models.UniqueConstraint(
                fields=['learning_unit', 'import_key'], name='content_flashcard_unique_import_key',
            ),
        ]

    def __str__(self):
        return self.question[:60]


class Media(models.Model):
    """Datei (z. B. Bild) zu einer Lernkarte."""

    flashcard = models.ForeignKey(
        Flashcard, on_delete=models.CASCADE, related_name='media', verbose_name='Lernkarte',
    )
    file = models.FileField('Datei', upload_to='flashcards/')
    mime_type = models.CharField('MIME-Typ', max_length=100)
    alt = models.CharField(
        'Alternativtext', max_length=300, blank=True, default='',
        help_text='Beschreibung des Bildes für Screenreader. Leer bei reiner Dekoration.',
    )

    class Meta:
        db_table = 'content_media'
        verbose_name = 'Medium'
        verbose_name_plural = 'Medien'

    def __str__(self):
        return self.file.name
