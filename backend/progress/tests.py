"""Tests der Datenbankregeln aus dem DB-Prototyp v2 (Issue #11)."""

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.db.models import RestrictedError
from django.test import TestCase
from django.utils import timezone

from assessments.models import Attempt, Task, Test
from content.models import Flashcard, LearningUnit

from .models import CardBookmark, CardResult, KnowledgeState, ReviewState


class DatenbankRegelnTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user('schueler1')
        cls.unit = LearningUnit.objects.create(title='Datenstrukturen')
        cls.card = Flashcard.objects.create(learning_unit=cls.unit, question='Q', answer='A')

    def assertIntegrityError(self, func):
        with self.assertRaises(IntegrityError), transaction.atomic():
            func()

    def review_state(self):
        return ReviewState.objects.create(
            user=self.user, flashcard=self.card, next_review=timezone.now(),
            algorithm='sm2', params={'ef': 2.5, 'interval': 1},
        )

    def test_neuer_benutzer_ist_schueler_ohne_ad_guid(self):
        self.assertEqual(self.user.role, 'student')
        self.assertTrue(self.user.is_student)
        self.assertIsNone(self.user.ad_guid)
        # Mehrere lokale Konten ohne GUID sind erlaubt.
        get_user_model().objects.create_user('schueler2')

    def test_ungueltige_rolle_wird_abgelehnt(self):
        self.assertIntegrityError(
            lambda: get_user_model().objects.create_user('x', role='hacker'))

    def test_nur_ein_wiederholungsstatus_je_benutzer_und_karte(self):
        self.review_state()
        self.assertIntegrityError(self.review_state)

    def test_bewertung_nur_0_bis_5(self):
        CardResult.objects.create(user=self.user, flashcard=self.card, rating=5)
        self.assertIntegrityError(
            lambda: CardResult.objects.create(user=self.user, flashcard=self.card, rating=6))

    def test_markierung_nur_einmal_je_karte(self):
        CardBookmark.objects.create(user=self.user, flashcard=self.card)
        self.assertIntegrityError(
            lambda: CardBookmark.objects.create(user=self.user, flashcard=self.card))

    def test_wissensstand_nur_einmal_je_lerninhalt(self):
        KnowledgeState.objects.create(user=self.user, learning_unit=self.unit)
        self.assertIntegrityError(
            lambda: KnowledgeState.objects.create(user=self.user, learning_unit=self.unit))

    def test_punkte_nicht_ueber_maximum(self):
        test = Test.objects.create(learning_unit=self.unit, title='Kapiteltest')
        Attempt.objects.create(user=self.user, test=test, score=8, max_score=10)
        self.assertIntegrityError(
            lambda: Attempt.objects.create(user=self.user, test=test, score=11, max_score=10))

    def test_benutzer_mit_lerndaten_kann_nicht_geloescht_werden(self):
        # Löschen oder Anonymisieren ist noch offen (Protokoll #4, #7).
        CardResult.objects.create(user=self.user, flashcard=self.card, rating=4)
        with self.assertRaises(RestrictedError):
            self.user.delete()

    def test_benutzer_ohne_lerndaten_kann_geloescht_werden(self):
        get_user_model().objects.create_user('leer').delete()

    def test_karte_mit_ergebnissen_kann_nicht_geloescht_werden(self):
        CardResult.objects.create(user=self.user, flashcard=self.card, rating=3)
        with self.assertRaises(RestrictedError):
            self.card.delete()

    def test_lerninhalt_loescht_karten_ohne_ergebnisse_mit(self):
        unit = LearningUnit.objects.create(title='Leer')
        Flashcard.objects.create(learning_unit=unit, question='Q', answer='A')
        unit.delete()
        self.assertFalse(Flashcard.objects.filter(learning_unit_id=unit.pk).exists())

    def test_lerninhalt_mit_test_kann_nicht_geloescht_werden(self):
        unit = LearningUnit.objects.create(title='Mit Test')
        Test.objects.create(learning_unit=unit, title='T')
        with self.assertRaises(RestrictedError):
            unit.delete()

    def test_import_key_je_lerninhalt_eindeutig(self):
        Flashcard.objects.create(learning_unit=self.unit, question='1', answer='1', import_key='k1')
        self.assertIntegrityError(lambda: Flashcard.objects.create(
            learning_unit=self.unit, question='2', answer='2', import_key='k1'))
        # In einem anderen Lerninhalt ist derselbe Schlüssel erlaubt.
        other = LearningUnit.objects.create(title='Anderer')
        Flashcard.objects.create(learning_unit=other, question='3', answer='3', import_key='k1')

    def test_aufgabentyp_wird_geprueft(self):
        test = Test.objects.create(learning_unit=self.unit, title='T')
        Task.objects.create(test=test, type='cloze', question='Q', solution={'answer': 'WHERE'})
        self.assertIntegrityError(lambda: Task.objects.create(
            test=test, type='essay', question='Q', solution={}))
