"""REST-Schnittstelle zum Frontend (Issues #12, #13, #14)."""

from django.urls import path

from . import views

urlpatterns = [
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
