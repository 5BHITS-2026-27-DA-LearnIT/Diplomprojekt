from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import include, path
from rest_framework.response import Response
from rest_framework.test import APIClient, APIRequestFactory
from rest_framework.views import APIView

from .mixins import OwnedByUserMixin


class GeschuetzteView(APIView):
    """Nur für Tests: View ohne eigene Einstellungen, nutzt die globalen."""

    def get(self, request):
        return Response({'user': request.user.username})

    def post(self, request):
        return Response({'ok': True})


urlpatterns = [
    path('api/', include('api.urls')),
    path('test/geschuetzt/', GeschuetzteView.as_view()),
]


@override_settings(ROOT_URLCONF=__name__)
class SicherheitsGrundeinstellungenTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user('schueler1', password='Test-Passwort-123')

    def setUp(self):
        # Wie im Browser: CSRF wird auch für angemeldete Benutzer geprüft.
        self.client = APIClient(enforce_csrf_checks=True)

    def test_ohne_anmeldung_kein_zugriff(self):
        response = self.client.get('/test/geschuetzt/')
        self.assertEqual(response.status_code, 403)

    def test_mit_anmeldung_zugriff(self):
        self.client.force_login(self.user)
        response = self.client.get('/test/geschuetzt/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'user': 'schueler1'})

    def test_post_ohne_csrf_token_wird_abgelehnt(self):
        self.client.force_login(self.user)
        response = self.client.post('/test/geschuetzt/', {}, format='json')
        self.assertEqual(response.status_code, 403)
        self.assertIn('CSRF', response.json()['detail'])

    def test_post_mit_csrf_token_aus_cookie_klappt(self):
        self.client.force_login(self.user)
        self.client.get('/api/auth/csrf/')
        token = self.client.cookies['csrftoken'].value
        response = self.client.post('/test/geschuetzt/', {}, format='json', HTTP_X_CSRFTOKEN=token)
        self.assertEqual(response.status_code, 200)

    def test_csrf_endpunkt_ohne_anmeldung_erreichbar_und_setzt_cookie(self):
        response = self.client.get('/api/auth/csrf/')
        self.assertEqual(response.status_code, 204)
        self.assertIn('csrftoken', response.cookies)

    def test_antwort_ist_standardmaessig_json(self):
        self.client.force_login(self.user)
        response = self.client.get('/test/geschuetzt/', HTTP_ACCEPT='application/json')
        self.assertEqual(response['Content-Type'], 'application/json')


class AnmeldungTests(TestCase):
    """Login, Logout und aktueller Benutzer (Issue #13)."""

    PASSWORT = 'Test-Passwort-123'

    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            'schueler1', password=cls.PASSWORT, first_name='Test', role='student')

    def setUp(self):
        cache.clear()  # Zähler der Login-Begrenzung zurücksetzen
        self.client = APIClient(enforce_csrf_checks=True)

    def csrf(self):
        self.client.get('/api/auth/csrf/')
        return self.client.cookies['csrftoken'].value

    def login(self, username='schueler1', password=PASSWORT):
        return self.client.post(
            '/api/auth/login/', {'username': username, 'password': password},
            format='json', HTTP_X_CSRFTOKEN=self.csrf())

    def test_login_liefert_benutzer_und_startet_sitzung(self):
        response = self.login()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            'id': self.user.id, 'username': 'schueler1', 'first_name': 'Test',
            'last_name': '', 'email': '', 'role': 'student',
        })
        self.assertIn('sessionid', response.cookies)
        self.assertEqual(self.client.get('/api/auth/me/').status_code, 200)

    def test_login_ohne_csrf_token_wird_abgelehnt(self):
        response = self.client.post(
            '/api/auth/login/', {'username': 'schueler1', 'password': self.PASSWORT},
            format='json')
        self.assertEqual(response.status_code, 403)

    def test_falsches_passwort(self):
        response = self.login(password='falsch')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(), {'non_field_errors': ['Benutzername oder Passwort falsch.']})
        self.assertEqual(self.client.get('/api/auth/me/').status_code, 403)

    def test_unbekannter_benutzer_gleiche_meldung(self):
        response = self.login(username='gibtsnicht')
        self.assertEqual(
            response.json(), {'non_field_errors': ['Benutzername oder Passwort falsch.']})

    def test_deaktivierter_benutzer_kann_sich_nicht_anmelden(self):
        get_user_model().objects.filter(pk=self.user.pk).update(is_active=False)
        self.assertEqual(self.login().status_code, 400)

    def test_fehlende_felder(self):
        response = self.client.post(
            '/api/auth/login/', {}, format='json', HTTP_X_CSRFTOKEN=self.csrf())
        self.assertEqual(response.status_code, 400)
        self.assertEqual(set(response.json()), {'username', 'password'})

    def test_me_ohne_anmeldung(self):
        self.assertEqual(self.client.get('/api/auth/me/').status_code, 403)

    def test_logout_beendet_sitzung(self):
        self.login()
        # Django erneuert das CSRF-Token beim Login, daher neu lesen.
        token = self.client.cookies['csrftoken'].value
        response = self.client.post('/api/auth/logout/', HTTP_X_CSRFTOKEN=token)
        self.assertEqual(response.status_code, 204)
        self.assertEqual(self.client.get('/api/auth/me/').status_code, 403)

    def test_logout_ohne_csrf_token_wird_abgelehnt(self):
        self.login()
        self.assertEqual(self.client.post('/api/auth/logout/').status_code, 403)
        self.assertEqual(self.client.get('/api/auth/me/').status_code, 200)

    def test_login_versuche_werden_begrenzt(self):
        from rest_framework.throttling import ScopedRateThrottle

        # DRF liest die Raten beim Import, daher hier direkt auf 3/min setzen.
        with mock.patch.object(ScopedRateThrottle, 'THROTTLE_RATES', {'login': '3/min'}):
            for _ in range(3):
                self.assertEqual(self.login(password='falsch').status_code, 400)
            response = self.login()
        self.assertEqual(response.status_code, 429)


class OwnedByUserMixinTests(SimpleTestCase):
    class BasisView:
        def get_queryset(self):
            return self.queryset

    class View(OwnedByUserMixin, BasisView):
        pass

    def setUp(self):
        self.user = mock.sentinel.user
        self.view = self.View()
        self.view.request = APIRequestFactory().get('/')
        self.view.request.user = self.user
        self.view.queryset = mock.Mock()

    def test_queryset_wird_auf_benutzer_gefiltert(self):
        self.view.get_queryset()
        self.view.queryset.filter.assert_called_once_with(user=self.user)

    def test_eigenes_besitzerfeld(self):
        self.view.owner_field = 'student'
        self.view.get_queryset()
        self.view.queryset.filter.assert_called_once_with(student=self.user)

    def test_anlegen_setzt_benutzer_aus_sitzung(self):
        serializer = mock.Mock()
        self.view.perform_create(serializer)
        serializer.save.assert_called_once_with(user=self.user)
