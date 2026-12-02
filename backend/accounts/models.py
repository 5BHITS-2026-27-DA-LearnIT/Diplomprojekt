from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Benutzer der Lernplattform (Tabelle accounts_user, DB-Prototyp v2).

    Passwort, Name, E-Mail, is_active usw. kommen von AbstractUser.
    Bei Konten aus dem Active Directory entspricht ``username`` dem
    sAMAccountName; lokale Testkonten haben keine ``ad_guid``.
    """

    class Role(models.TextChoices):
        STUDENT = 'student', 'Schüler'
        TEACHER = 'teacher', 'Lehrkraft'
        ADMIN = 'admin', 'Administrator'

    role = models.CharField('Rolle', max_length=10, choices=Role.choices, default=Role.STUDENT)
    ad_guid = models.CharField(
        'AD-GUID', max_length=36, unique=True, null=True, blank=True,
        help_text='objectGUID aus dem Active Directory, leer bei lokalen Konten.',
    )

    class Meta(AbstractUser.Meta):
        db_table = 'accounts_user'
        constraints = [
            models.CheckConstraint(
                condition=models.Q(role__in=['student', 'teacher', 'admin']),
                name='accounts_user_role_valid',
            ),
        ]

    @property
    def is_student(self):
        return self.role == self.Role.STUDENT

    @property
    def is_teacher(self):
        return self.role == self.Role.TEACHER
