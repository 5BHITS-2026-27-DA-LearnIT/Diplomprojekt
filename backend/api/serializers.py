from django.contrib.auth import authenticate, get_user_model
from rest_framework import serializers

from adaptive import sm2
from content.models import Flashcard, LearningUnit, Media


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


class LearningUnitSerializer(serializers.ModelSerializer):
    """Lerninhalt (Thema) mit Anzahl Karten und fälligen Karten."""

    card_count = serializers.IntegerField(read_only=True)
    due_count = serializers.IntegerField(
        read_only=True, help_text='Fällige Wiederholungen plus neue Karten (Tageslimit).')

    class Meta:
        model = LearningUnit
        fields = ['id', 'title', 'description', 'card_count', 'due_count']
        read_only_fields = fields


class MediaSerializer(serializers.ModelSerializer):
    url = serializers.FileField(source='file', read_only=True, use_url=True)

    class Meta:
        model = Media
        fields = ['url', 'mime_type', 'alt']
        read_only_fields = fields


class FlashcardSerializer(serializers.ModelSerializer):
    media = MediaSerializer(many=True, read_only=True)

    class Meta:
        model = Flashcard
        fields = ['id', 'learning_unit', 'question', 'answer', 'media']
        read_only_fields = fields


class DueFlashcardSerializer(serializers.Serializer):
    """Fällige Karte: die Lernkarte plus Lernstatus des Benutzers."""

    flashcard = FlashcardSerializer()
    is_new = serializers.BooleanField(help_text='Noch nie bewertet.')
    next_review = serializers.DateTimeField(
        allow_null=True, help_text='Geplanter Termin, bei neuen Karten null.')


class ReviewSerializer(serializers.Serializer):
    """Bewertung einer Lernkarte (SM-2: 0 = gar nicht gewusst, 5 = perfekt)."""

    rating = serializers.IntegerField(min_value=sm2.QUALITY_MIN, max_value=sm2.QUALITY_MAX)
    response_time_ms = serializers.IntegerField(min_value=0, required=False, allow_null=True)


class ReviewResultSerializer(serializers.Serializer):
    flashcard = serializers.IntegerField(source='flashcard_id')
    next_review = serializers.DateTimeField()
    interval_days = serializers.IntegerField(source='params.interval')
    repetitions = serializers.IntegerField(source='params.repetitions')
