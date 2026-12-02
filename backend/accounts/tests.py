from django.contrib.auth import get_user_model
from django.test import TestCase


class UserModelTests(TestCase):
    def test_eigenes_benutzermodell_ist_aktiv(self):
        self.assertEqual(get_user_model()._meta.label, 'accounts.User')

    def test_benutzer_anlegen_speichert_passwort_als_hash(self):
        user = get_user_model().objects.create_user(username='test', password='Geheim123!')
        self.assertNotEqual(user.password, 'Geheim123!')
        self.assertTrue(user.check_password('Geheim123!'))


class AdminTests(TestCase):
    def test_admin_login_seite_erreichbar(self):
        response = self.client.get('/admin/login/')
        self.assertEqual(response.status_code, 200)

    def test_admin_ohne_login_leitet_weiter(self):
        response = self.client.get('/admin/')
        self.assertEqual(response.status_code, 302)


class CreateTestAccountsCommandTests(TestCase):
    def call(self, *args):
        from io import StringIO

        from django.core.management import call_command

        out = StringIO()
        call_command('create_test_accounts', *args, stdout=out)
        return out.getvalue()

    def test_legt_konten_je_rolle_an(self):
        self.call('--password', 'Lern-Plattform-2026')
        User = get_user_model()
        roles = dict(User.objects.values_list('username', 'role'))
        self.assertEqual(roles, {
            'schueler1': 'student', 'schueler2': 'student', 'schueler3': 'student',
            'lehrer1': 'teacher', 'admin1': 'admin',
        })
        self.assertTrue(User.objects.get(username='schueler1').check_password('Lern-Plattform-2026'))
        self.assertTrue(User.objects.get(username='admin1').is_staff)
        self.assertFalse(User.objects.get(username='lehrer1').is_staff)

    def test_mehrfach_ausfuehrbar(self):
        self.call('--password', 'Lern-Plattform-2026')
        self.call('--password', 'Anderes-Passwort-2026')
        User = get_user_model()
        self.assertEqual(User.objects.count(), 5)
        self.assertTrue(User.objects.get(username='schueler2').check_password('Anderes-Passwort-2026'))

    def test_ohne_oder_mit_schwachem_passwort_fehler(self):
        from unittest import mock

        from django.core.management.base import CommandError

        with mock.patch.dict('os.environ', {}, clear=False) as env:
            env.pop('DJANGO_TEST_ACCOUNT_PASSWORD', None)
            with self.assertRaises(CommandError):
                self.call()
        with self.assertRaises(CommandError):
            self.call('--password', '123')
        self.assertFalse(get_user_model().objects.exists())
