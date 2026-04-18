from django.db import models
from django.core.validators import MinLengthValidator
from users.models import Users


# Create your models here.
class Quiz(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField(max_length=256, validators=[MinLengthValidator(10)])
    time_limit = models.DurationField()
    created_by = models.ForeignKey(
        Users, on_delete=models.CASCADE, related_name="quizzes"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Question(models.Model):
    QUIZ_CHOICES = [
        ("mcq", "MCQ"),
        ("true_false", "True_False"),
    ]
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    question_text = models.TextField(null=False, validators=[MinLengthValidator(10)])
    question_type = models.CharField(choices=QUIZ_CHOICES)

    def __str__(self):
        return self.question_text


class Option(models.Model):
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE, related_name="options"
    )
    option = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.option
