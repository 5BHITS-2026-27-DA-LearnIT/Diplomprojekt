"""Legt lokale Testkonten je Rolle an (Issue #13). Keine echten Schülerdaten.

Aufruf:
    python manage.py create_test_accounts --password <passwort>

Ohne --password wird DJANGO_TEST_ACCOUNT_PASSWORD verwendet. Mehrfach
ausführbar: Vorhandene Testkonten bekommen Rolle und Passwort neu gesetzt.
"""

import os

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

TEST_ACCOUNTS = [
    # Benutzername, Vorname, Nachname, Rolle
    ('schueler1', 'Test', 'Schüler 1', 'student'),
    ('schueler2', 'Test', 'Schüler 2', 'student'),
    ('schueler3', 'Test', 'Schüler 3', 'student'),
    ('lehrer1', 'Test', 'Lehrkraft', 'teacher'),
    ('admin1', 'Test', 'Administrator', 'admin'),
]


class Command(BaseCommand):
    help = 'Legt lokale Testkonten je Rolle an (schueler1-3, lehrer1, admin1).'

    def add_arguments(self, parser):
        parser.add_argument('--password', help='Passwort für alle Testkonten.')

    def handle(self, *args, **options):
        password = options['password'] or os.environ.get('DJANGO_TEST_ACCOUNT_PASSWORD')
        if not password:
            raise CommandError(
                'Passwort fehlt: --password angeben oder DJANGO_TEST_ACCOUNT_PASSWORD setzen.')
        try:
            validate_password(password)
        except ValidationError as error:
            raise CommandError('Passwort zu schwach: ' + ' '.join(error.messages))

        User = get_user_model()
        with transaction.atomic():
            for username, first_name, last_name, role in TEST_ACCOUNTS:
                user, created = User.objects.get_or_create(username=username)
                user.first_name = first_name
                user.last_name = last_name
                user.role = role
                # Nur das Administrator-Konto darf in den Django-Admin.
                user.is_staff = user.is_superuser = role == 'admin'
                user.is_active = True
                user.set_password(password)
                user.save()
                status = 'angelegt' if created else 'aktualisiert'
                self.stdout.write(f'{username} ({role}) {status}')
        self.stdout.write(self.style.SUCCESS(f'{len(TEST_ACCOUNTS)} Testkonten bereit.'))
