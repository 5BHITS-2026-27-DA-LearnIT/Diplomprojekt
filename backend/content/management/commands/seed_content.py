"""Legt Testdaten an: Lerninhalte und Lernkarten aus Softwareentwicklung (Issue #16).

Aufruf:
    python manage.py seed_content

Mehrfach ausführbar: Lerninhalte und Karten werden über ``import_key``
wiedererkannt und auf den Stand aus ``content/seed_data.py`` gebracht.
Nichts wird gelöscht, damit vorhandene Lernergebnisse erhalten bleiben.
Keine echten Schülerdaten.
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from content.models import Flashcard, LearningUnit
from content.seed_data import LEARNING_UNITS


class Command(BaseCommand):
    help = 'Legt Lerninhalte und Lernkarten zum Testen an (mehrfach ausführbar).'

    def handle(self, *args, **options):
        created_units = created_cards = 0
        with transaction.atomic():
            for unit_position, data in enumerate(LEARNING_UNITS):
                unit, created = LearningUnit.objects.update_or_create(
                    import_key=data['import_key'],
                    defaults={
                        'title': data['title'],
                        'description': data['description'],
                        'position': unit_position,
                        'is_published': True,
                    },
                )
                created_units += created
                for card_position, (key, question, answer) in enumerate(data['cards']):
                    _, created = Flashcard.objects.update_or_create(
                        learning_unit=unit, import_key=key,
                        defaults={
                            'question': question,
                            'answer': answer,
                            'position': card_position,
                        },
                    )
                    created_cards += created
                self.stdout.write(f'{unit.title}: {len(data["cards"])} Karten')

        self.stdout.write(self.style.SUCCESS(
            f'Fertig: {created_units} Lerninhalte und {created_cards} Karten neu angelegt, '
            'der Rest aktualisiert.'))
