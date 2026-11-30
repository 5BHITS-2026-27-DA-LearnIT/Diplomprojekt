"""REST-Schnittstelle zum Frontend. Weitere Endpunkte folgen in #13 und #14."""

from django.urls import path

from . import views

urlpatterns = [
    path('auth/csrf/', views.CsrfView.as_view(), name='csrf'),
]
