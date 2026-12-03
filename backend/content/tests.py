"""Tests zu den Testdaten (Issue #16)."""

from io import StringIO

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from content.models import Flashcard, LearningUnit
from content.seed_data import LEARNING_UNITS
from progress.models import CardResult

CARD_TOTAL = sum(len(unit['cards']) for unit in LEARNING_UNITS)


def seed():
    call_command('seed_content', stdout=StringIO())


class SeedContentTests(TestCase):
    def test_legt_veroeffentlichte_inhalte_und_karten_an(self):
        seed()
        self.assertEqual(LearningUnit.objects.count(), len(LEARNING_UNITS))
        self.assertFalse(LearningUnit.objects.filter(is_published=False).exists())
        self.assertEqual(Flashcard.objects.count(), CARD_TOTAL)

    def test_mehrfach_ausfuehrbar_ohne_doppelte(self):
        seed()
        seed()
        self.assertEqual(LearningUnit.objects.count(), len(LEARNING_UNITS))
        self.assertEqual(Flashcard.objects.count(), CARD_TOTAL)

    def test_stellt_geaenderte_karte_wieder_her(self):
        seed()
        card = Flashcard.objects.get(import_key='http-01')
        card.answer = 'geändert'
        card.save()
        seed()
        card.refresh_from_db()
        self.assertEqual(card.answer, 'POST')

    def test_import_keys_sind_eindeutig(self):
        unit_keys = [unit['import_key'] for unit in LEARNING_UNITS]
        self.assertEqual(len(unit_keys), len(set(unit_keys)))
        for unit in LEARNING_UNITS:
            card_keys = [key for key, _, _ in unit['cards']]
            self.assertEqual(len(card_keys), len(set(card_keys)), unit['import_key'])

    def test_bleibt_mit_vorhandenen_lernergebnissen_ausfuehrbar(self):
        """Ergebnisse sperren Karten (RESTRICT), der Befehl darf daran nicht scheitern."""
        seed()
        user = get_user_model().objects.create_user('schueler', password='x')
        CardResult.objects.create(user=user, flashcard=Flashcard.objects.first(), rating=4)
        seed()
        self.assertEqual(CardResult.objects.count(), 1)

    def test_api_liefert_testdaten(self):
        """Zusammenspiel mit der API: Themen und fällige Karten sind sichtbar."""
        seed()
        user = get_user_model().objects.create_user('schueler', password='x')
        client = APIClient()
        client.force_authenticate(user)

        units = client.get('/api/learning-units/').json()
        self.assertEqual([u['title'] for u in units], [u['title'] for u in LEARNING_UNITS])
        self.assertEqual(units[0]['card_count'], len(LEARNING_UNITS[0]['cards']))

        due = client.get('/api/flashcards/due/').json()
        self.assertEqual(len(due), min(CARD_TOTAL, settings.NEW_CARDS_PER_DAY))
        self.assertTrue(all(d['is_new'] for d in due))
