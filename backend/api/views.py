from django.contrib.auth import login, logout
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import generics
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from content.models import LearningUnit
from progress import services

from .serializers import (
    DueFlashcardSerializer,
    FlashcardSerializer,
    LearningUnitSerializer,
    LoginSerializer,
    ReviewResultSerializer,
    ReviewSerializer,
    UserSerializer,
)


@method_decorator(ensure_csrf_cookie, name='dispatch')
class CsrfView(APIView):
    """Setzt das Cookie ``csrftoken``.

    Das Frontend ruft diesen Endpunkt beim Start auf. Danach liest es das
    Cookie und schickt den Wert bei POST, PUT, PATCH und DELETE im Header
    ``X-CSRFToken`` mit. Ohne Anmeldung erreichbar, weil auch der Login
    selbst ein POST mit CSRF-Token ist.
    """

    permission_classes = [AllowAny]

    @extend_schema(
        summary='CSRF-Cookie setzen',
        responses={204: OpenApiResponse(description='Cookie csrftoken gesetzt')},
    )
    def get(self, request):
        return Response(status=204)


# DRF prüft CSRF nur für bereits angemeldete Benutzer. Beim Login ist noch
# niemand angemeldet, daher wird CSRF hier ausdrücklich verlangt
# (Schutz vor Login-CSRF).
@method_decorator(csrf_protect, name='dispatch')
class LoginView(APIView):
    """``POST /api/auth/login/`` mit ``{"username": ..., "password": ...}``.

    Antwort: der angemeldete Benutzer. Django erneuert beim Login das
    CSRF-Token, das Frontend muss das Cookie danach neu lesen.
    """

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'

    @extend_schema(
        summary='Anmelden',
        request=LoginSerializer,
        responses={
            200: UserSerializer,
            400: OpenApiResponse(description='Benutzername oder Passwort falsch'),
            403: OpenApiResponse(description='CSRF-Token fehlt'),
            429: OpenApiResponse(description='Zu viele Versuche'),
        },
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        login(request, user)
        return Response(UserSerializer(user).data)


class LogoutView(APIView):
    """``POST /api/auth/logout/``: beendet die Sitzung."""

    @extend_schema(
        summary='Abmelden', request=None,
        responses={204: OpenApiResponse(description='Sitzung beendet')},
    )
    def post(self, request):
        logout(request)
        return Response(status=204)


class MeView(APIView):
    """``GET /api/auth/me/``: der angemeldete Benutzer, sonst 403."""

    @extend_schema(summary='Angemeldeter Benutzer', responses=UserSerializer)
    def get(self, request):
        return Response(UserSerializer(request.user).data)


# --- Lernen (Issue #14) ---
# Die Views lesen nur die Anfrage und rufen progress.services auf. Alle
# Daten zu Lernstand und Ergebnissen beziehen sich auf request.user.


class LearningUnitListView(generics.ListAPIView):
    """``GET /api/learning-units/``: veröffentlichte Lerninhalte."""

    serializer_class = LearningUnitSerializer
    pagination_class = None

    def get_queryset(self):
        return services.learning_units_with_counts(self.request.user)


class LearningUnitDetailView(generics.RetrieveAPIView):
    """``GET /api/learning-units/{id}/``: ein veröffentlichter Lerninhalt."""

    serializer_class = LearningUnitSerializer
    queryset = LearningUnit.objects.none()  # nur für das OpenAPI-Schema

    def get_object(self):
        units = services.learning_units_with_counts(self.request.user, pk=self.kwargs['pk'])
        if not units:
            raise Http404
        return units[0]


class LearningUnitFlashcardsView(generics.ListAPIView):
    """``GET /api/learning-units/{id}/flashcards/``: alle Karten eines Lerninhalts."""

    serializer_class = FlashcardSerializer
    pagination_class = None

    def get_queryset(self):
        unit = get_object_or_404(LearningUnit, pk=self.kwargs['pk'], is_published=True)
        return (
            services.published_flashcards()
            .filter(learning_unit=unit)
            .prefetch_related('media')
            .order_by('position', 'id')
        )


class DueFlashcardsView(generics.ListAPIView):
    """``GET /api/flashcards/due/``: fällige Karten des angemeldeten Benutzers.

    Optional ``?learning_unit=<id>``. Reihenfolge: zuerst Wiederholungen
    (älteste zuerst), dann neue Karten bis zum Tageslimit.
    """

    serializer_class = DueFlashcardSerializer
    pagination_class = None
    queryset = LearningUnit.objects.none()  # nur für das OpenAPI-Schema

    @extend_schema(
        summary='Fällige Karten',
        parameters=[OpenApiParameter(
            'learning_unit', OpenApiTypes.INT, description='Nur Karten dieses Lerninhalts')],
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        unit = None
        unit_id = self.request.query_params.get('learning_unit')
        if unit_id is not None:
            if not unit_id.isdigit():
                raise ValidationError({'learning_unit': ['Muss eine Zahl sein.']})
            unit = get_object_or_404(LearningUnit, pk=unit_id, is_published=True)
        return services.due_flashcards(self.request.user, learning_unit=unit)


class FlashcardReviewView(APIView):
    """``POST /api/flashcards/{id}/review/``: Bewertung einer Karte abschicken.

    Speichert das Lernergebnis und plant mit SM-2 die nächste Wiederholung.
    """

    @extend_schema(
        summary='Karte bewerten',
        request=ReviewSerializer,
        responses={201: ReviewResultSerializer, 404: OpenApiResponse(description='Karte unbekannt')},
    )
    def post(self, request, pk):
        flashcard = get_object_or_404(services.published_flashcards(), pk=pk)
        serializer = ReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        state = services.record_card_review(
            request.user, flashcard,
            rating=serializer.validated_data['rating'],
            response_time_ms=serializer.validated_data.get('response_time_ms'),
        )
        return Response(ReviewResultSerializer(state).data, status=201)
