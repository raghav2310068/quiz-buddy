from django.contrib import admin
from .models import Answer, Attempt


# Register your models here.
class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 0


@admin.register(Attempt)
class AttemptsAdmin(admin.ModelAdmin):
    list_display = ("user", "quiz", "score", "started_at", "completed_at")
    search_fields = ("user__username", "quiz__title")
    inlines = [AnswerInline]


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ("attempt", "question", "selected_option")
    search_fields = (
        "attempt__user__username",
        "question__question_text",
        "selected_option__option",
    )
