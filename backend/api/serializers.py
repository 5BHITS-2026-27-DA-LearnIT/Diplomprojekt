from django.contrib.auth import authenticate, get_user_model
from rest_framework import serializers


class UserSerializer(serializers.ModelSerializer):
    """Der angemeldete Benutzer, wie ihn das Frontend sieht."""

    class Meta:
        model = get_user_model()
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'role']
        read_only_fields = fields


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(trim_whitespace=False, style={'input_type': 'password'})

    def validate(self, attrs):
        # authenticate() fragt alle AUTHENTICATION_BACKENDS der Reihe nach.
        # Kommt später django-auth-ldap dazu, ändert sich hier nichts.
        user = authenticate(
            request=self.context.get('request'),
            username=attrs['username'],
            password=attrs['password'],
        )
        if user is None:
            # Absichtlich ohne Hinweis, ob der Benutzername existiert.
            raise serializers.ValidationError(
                'Benutzername oder Passwort falsch.', code='authorization',
            )
        attrs['user'] = user
        return attrs
