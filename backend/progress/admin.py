from django.contrib import admin

from .models import CardResult, ReviewState, TaskResult


# Nur zum Nachsehen beim Entwickeln. Lernergebnisse sind unveränderlich,
# daher ohne Bearbeiten.
class ReadOnlyAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(CardResult)
class CardResultAdmin(ReadOnlyAdmin):
    list_display = ('user', 'flashcard', 'rating', 'answered_at')
    list_filter = ('rating',)


@admin.register(TaskResult)
class TaskResultAdmin(ReadOnlyAdmin):
    list_display = ('user', 'task', 'is_correct', 'answered_at')


@admin.register(ReviewState)
class ReviewStateAdmin(ReadOnlyAdmin):
    list_display = ('user', 'flashcard', 'next_review', 'algorithm')
