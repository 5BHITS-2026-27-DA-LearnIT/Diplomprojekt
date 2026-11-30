from unittest import mock

from django.contrib.auth import get_user_model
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
