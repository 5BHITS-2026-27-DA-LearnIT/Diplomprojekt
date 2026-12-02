"""Tests der Lern-Endpunkte (Issue #14)."""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from content.models import Flashcard, LearningUnit
from progress.models import CardResult, ReviewState


class LernenTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.user = User.objects.create_user('schueler1')
        cls.other = User.objects.create_user('schueler2')
        cls.unit = LearningUnit.objects.create(title='Datenstrukturen', is_published=True, position=1)
        cls.cards = [
            Flashcard.objects.create(learning_unit=cls.unit, question=f'F{i}', answer=f'A{i}',
                                     position=i)
            for i in range(3)
        ]
        cls.hidden = LearningUnit.objects.create(title='Entwurf', is_published=False)
        cls.hidden_card = Flashcard.objects.create(learning_unit=cls.hidden, question='X', answer='Y')

    def setUp(self):
        self.client = APIClient()
        self.client.force_login(self.user)

    def review(self, card, rating, **extra):
        return self.client.post(
            f'/api/flashcards/{card.pk}/review/', {'rating': rating, **extra}, format='json')

    # --- Zugriff ---

    def test_ohne_anmeldung_kein_zugriff(self):
        client = APIClient()
        for url in ['/api/learning-units/', f'/api/learning-units/{self.unit.pk}/',
                    f'/api/learning-units/{self.unit.pk}/flashcards/', '/api/flashcards/due/']:
            self.assertEqual(client.get(url).status_code, 403, url)
        self.assertEqual(
            client.post(f'/api/flashcards/{self.cards[0].pk}/review/', {'rating': 4},
                        format='json').status_code, 403)

    # --- Lerninhalte ---

    def test_lerninhalte_nur_veroeffentlichte_mit_zaehlern(self):
        response = self.client.get('/api/learning-units/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [{
            'id': self.unit.pk, 'title': 'Datenstrukturen', 'description': '',
            'card_count': 3, 'due_count': 3,
        }])

    def test_lerninhalt_einzeln(self):
        response = self.client.get(f'/api/learning-units/{self.unit.pk}/')
        self.assertEqual(response.json()['due_count'], 3)
        self.assertEqual(self.client.get(f'/api/learning-units/{self.hidden.pk}/').status_code, 404)

    def test_karten_eines_lerninhalts(self):
        response = self.client.get(f'/api/learning-units/{self.unit.pk}/flashcards/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual([c['question'] for c in data], ['F0', 'F1', 'F2'])
        self.assertEqual(data[0], {
            'id': self.cards[0].pk, 'learning_unit': self.unit.pk,
            'question': 'F0', 'answer': 'A0', 'media': [],
        })

    def test_karten_eines_unveroeffentlichten_inhalts(self):
        response = self.client.get(f'/api/learning-units/{self.hidden.pk}/flashcards/')
        self.assertEqual(response.status_code, 404)

    # --- Fällige Karten ---

    def test_neue_karten_sind_faellig(self):
        data = self.client.get('/api/flashcards/due/').json()
        self.assertEqual([d['flashcard']['question'] for d in data], ['F0', 'F1', 'F2'])
        self.assertTrue(all(d['is_new'] and d['next_review'] is None for d in data))

    def test_bewertete_karte_ist_erst_spaeter_wieder_faellig(self):
        self.review(self.cards[0], 4)
        data = self.client.get('/api/flashcards/due/').json()
        self.assertEqual([d['flashcard']['question'] for d in data], ['F1', 'F2'])

    def test_wiederholung_zuerst_dann_neue_karten(self):
        ReviewState.objects.create(
            user=self.user, flashcard=self.cards[2], algorithm='sm2', params={},
            next_review=timezone.now() - timedelta(hours=1))
        data = self.client.get('/api/flashcards/due/').json()
        self.assertEqual([d['flashcard']['question'] for d in data], ['F2', 'F0', 'F1'])
        self.assertFalse(data[0]['is_new'])

    def test_faellig_ist_pro_benutzer(self):
        self.review(self.cards[0], 5)
        other = APIClient()
        other.force_login(self.other)
        self.assertEqual(len(other.get('/api/flashcards/due/').json()), 3)

    @override_settings(NEW_CARDS_PER_DAY=2)
    def test_tageslimit_neue_karten(self):
        self.assertEqual(len(self.client.get('/api/flashcards/due/').json()), 2)
        self.review(self.cards[0], 4)
        # Eine neue Karte heute begonnen -> noch 1 neue übrig.
        self.assertEqual(len(self.client.get('/api/flashcards/due/').json()), 1)
        self.assertEqual(self.client.get('/api/learning-units/').json()[0]['due_count'], 1)

    def test_filter_nach_lerninhalt(self):
        other_unit = LearningUnit.objects.create(title='SQL', is_published=True, position=2)
        Flashcard.objects.create(learning_unit=other_unit, question='S', answer='S')
        data = self.client.get(f'/api/flashcards/due/?learning_unit={other_unit.pk}').json()
        self.assertEqual([d['flashcard']['question'] for d in data], ['S'])
        self.assertEqual(self.client.get('/api/flashcards/due/?learning_unit=abc').status_code, 400)
        self.assertEqual(
            self.client.get(f'/api/flashcards/due/?learning_unit={self.hidden.pk}').status_code,
            404)

    # --- Bewertung ---

    def test_bewertung_speichert_ergebnis_und_plant(self):
        before = timezone.now()
        response = self.review(self.cards[0], 4, response_time_ms=3200)
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data['flashcard'], self.cards[0].pk)
        self.assertEqual((data['interval_days'], data['repetitions']), (1, 1))

        result = CardResult.objects.get()
        self.assertEqual((result.user, result.rating, result.response_time_ms),
                         (self.user, 4, 3200))
        state = ReviewState.objects.get()
        self.assertEqual(state.algorithm, 'sm2')
        self.assertEqual(state.params, {'easiness': 2.5, 'interval': 1, 'repetitions': 1})
        self.assertGreaterEqual(state.next_review, before + timedelta(days=1))

    def test_zweite_bewertung_6_tage(self):
        self.review(self.cards[0], 4)
        data = self.review(self.cards[0], 4).json()
        self.assertEqual(data['interval_days'], 6)
        self.assertEqual(ReviewState.objects.count(), 1)
        self.assertEqual(CardResult.objects.count(), 2)

    def test_ungueltige_bewertung(self):
        for body in [{'rating': 6}, {'rating': -1}, {}, {'rating': 'gut'},
                     {'rating': 3, 'response_time_ms': -5}]:
            response = self.client.post(
                f'/api/flashcards/{self.cards[0].pk}/review/', body, format='json')
            self.assertEqual(response.status_code, 400, body)
        self.assertFalse(CardResult.objects.exists())

    def test_bewertung_unveroeffentlichte_oder_unbekannte_karte(self):
        self.assertEqual(self.review(self.hidden_card, 4).status_code, 404)
        self.assertEqual(self.client.post('/api/flashcards/999999/review/', {'rating': 4},
                                          format='json').status_code, 404)

    def test_benutzer_kommt_aus_sitzung_nicht_aus_anfrage(self):
        self.review(self.cards[0], 4, user=self.other.pk)
        self.assertEqual(CardResult.objects.get().user, self.user)
