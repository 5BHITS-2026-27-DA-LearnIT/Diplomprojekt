from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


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
