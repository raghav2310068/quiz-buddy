from django.contrib import admin
from .models import Quiz, Option, Question


# Register your models here.
class InlineOptions(admin.TabularInline):
    model = Option
    extra = 2


class InlineQuestion(admin.StackedInline):
    model = Question
    extra = 2


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ["title", "time_limit", "created_by", "created_at"]
    search_fields = ["title"]
    inlines = [InlineQuestion]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ["quiz", "question_text", "question_type"]
    search_fields = ["quiz", "question_text"]
    inlines = [InlineOptions]


@admin.register(Option)
class OptionAdmin(admin.ModelAdmin):
    list_display = ("option", "question", "is_correct")
    search_fields = ("option", "question__question_text")
    list_filter = ("is_correct",)
