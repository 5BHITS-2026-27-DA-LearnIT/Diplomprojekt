from django.contrib.auth import login, logout
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .serializers import LoginSerializer, UserSerializer


@method_decorator(ensure_csrf_cookie, name='dispatch')
class CsrfView(APIView):
    """Setzt das Cookie ``csrftoken``.

    Das Frontend ruft diesen Endpunkt beim Start auf. Danach liest es das
    Cookie und schickt den Wert bei POST, PUT, PATCH und DELETE im Header
    ``X-CSRFToken`` mit. Ohne Anmeldung erreichbar, weil auch der Login
    selbst ein POST mit CSRF-Token ist.
    """

    permission_classes = [AllowAny]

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

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        login(request, user)
        return Response(UserSerializer(user).data)


class LogoutView(APIView):
    """``POST /api/auth/logout/``: beendet die Sitzung."""

    def post(self, request):
        logout(request)
        return Response(status=204)


class MeView(APIView):
    """``GET /api/auth/me/``: der angemeldete Benutzer, sonst 403."""

    def get(self, request):
        return Response(UserSerializer(request.user).data)
