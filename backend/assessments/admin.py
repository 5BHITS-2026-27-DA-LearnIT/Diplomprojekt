from django.contrib import admin

from .models import Attempt, Task, TaskMedia, Test


class TaskInline(admin.StackedInline):
    model = Task
    extra = 0
    fields = ('position', 'type', 'question', 'hint', 'solution', 'points')


@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    list_display = ('title', 'learning_unit', 'time_limit_min', 'is_published')
    list_filter = ('is_published', 'learning_unit')
    inlines = [TaskInline]


class TaskMediaInline(admin.TabularInline):
    model = TaskMedia
    extra = 0


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'test', 'type', 'points')
    list_filter = ('type', 'test')
    inlines = [TaskMediaInline]


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ('user', 'test', 'started_at', 'finished_at', 'score', 'max_score')
    list_filter = ('test',)
