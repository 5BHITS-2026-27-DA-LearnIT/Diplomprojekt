from django.contrib import admin

from .models import Flashcard, LearningUnit, Media


class FlashcardInline(admin.StackedInline):
    model = Flashcard
    extra = 0
    fields = ('position', 'question', 'answer', 'import_key')


@admin.register(LearningUnit)
class LearningUnitAdmin(admin.ModelAdmin):
    list_display = ('title', 'position', 'is_published', 'created_by', 'created_at')
    list_filter = ('is_published',)
    search_fields = ('title',)
    inlines = [FlashcardInline]


class MediaInline(admin.TabularInline):
    model = Media
    extra = 0


@admin.register(Flashcard)
class FlashcardAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'learning_unit', 'position')
    list_filter = ('learning_unit',)
    search_fields = ('question', 'answer')
    inlines = [MediaInline]
