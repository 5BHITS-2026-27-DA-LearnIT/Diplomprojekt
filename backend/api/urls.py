"""REST-Schnittstelle zum Frontend (Issues #12, #13, #14, #15)."""

from django.urls import path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from . import views

urlpatterns = [
    # OpenAPI-Schema (#15): /api/schema/ (YAML, ?format=json für JSON) und
    # Swagger-Oberfläche zum Ausprobieren unter /api/docs/.
    path('schema/', SpectacularAPIView.as_view(), name='schema'),
    path('docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='docs'),
    path('auth/csrf/', views.CsrfView.as_view(), name='csrf'),
    path('auth/login/', views.LoginView.as_view(), name='login'),
    path('auth/logout/', views.LogoutView.as_view(), name='logout'),
    path('auth/me/', views.MeView.as_view(), name='me'),
    path('learning-units/', views.LearningUnitListView.as_view(), name='learning-unit-list'),
    path('learning-units/<int:pk>/', views.LearningUnitDetailView.as_view(),
         name='learning-unit-detail'),
    path('learning-units/<int:pk>/flashcards/', views.LearningUnitFlashcardsView.as_view(),
         name='learning-unit-flashcards'),
    path('flashcards/due/', views.DueFlashcardsView.as_view(), name='flashcards-due'),
    path('flashcards/<int:pk>/review/', views.FlashcardReviewView.as_view(),
         name='flashcard-review'),
]
