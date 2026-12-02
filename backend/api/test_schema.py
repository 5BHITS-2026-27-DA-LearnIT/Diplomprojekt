"""Tests zum OpenAPI-Schema (Issue #15)."""

from contextlib import ExitStack
from io import StringIO
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

SCHEMA_FILE = Path(settings.BASE_DIR) / 'openapi.yaml'


def normalize(text):
    return text.replace('\r\n', '\n').strip()


class SchemaDateiTests(TestCase):
    def test_openapi_yaml_ist_aktuell(self):
        """Schlägt fehl, wenn die API geändert, das Schema aber nicht neu erzeugt wurde."""
        out = StringIO()
        call_command('spectacular', '--validate', '--fail-on-warn', stdout=out)
        self.assertEqual(
            normalize(SCHEMA_FILE.read_text(encoding='utf-8')), normalize(out.getvalue()),
            'openapi.yaml ist veraltet. Neu erzeugen mit: '
            'python manage.py spectacular --file openapi.yaml',
        )

    def test_alle_endpunkte_im_schema(self):
        schema = SCHEMA_FILE.read_text(encoding='utf-8')
        for path in ['/api/auth/csrf/', '/api/auth/login/', '/api/auth/logout/', '/api/auth/me/',
                     '/api/learning-units/', '/api/learning-units/{id}/',
                     '/api/learning-units/{id}/flashcards/', '/api/flashcards/due/',
                     '/api/flashcards/{id}/review/']:
            self.assertIn(f'  {path}:', schema)


class SchemaZugriffTests(TestCase):
    """Schema und Swagger sind nur beim Entwickeln ohne Anmeldung erreichbar."""

    def setUp(self):
        self.user = get_user_model().objects.create_user('schueler1')

    def permission(self, name):
        # drf-spectacular übernimmt SERVE_PERMISSIONS beim Import in die Views,
        # daher hier direkt an den Views setzen.
        from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
        from rest_framework import permissions

        cls = getattr(permissions, name)
        stack = ExitStack()
        for view in (SpectacularAPIView, SpectacularSwaggerView):
            stack.enter_context(mock.patch.object(view, 'permission_classes', [cls]))
        return stack

    def test_produktion_ohne_anmeldung_gesperrt(self):
        with self.permission('IsAuthenticated'):
            self.assertEqual(APIClient().get('/api/schema/').status_code, 403)

    def test_produktion_mit_anmeldung(self):
        client = APIClient()
        client.force_login(self.user)
        with self.permission('IsAuthenticated'):
            response = client.get('/api/schema/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'LearnIT API', response.content)

    def test_entwicklung_frei_und_swagger_erreichbar(self):
        with self.permission('AllowAny'):
            client = APIClient()
            self.assertEqual(client.get('/api/schema/?format=json').status_code, 200)
            self.assertEqual(client.get('/api/docs/').status_code, 200)
