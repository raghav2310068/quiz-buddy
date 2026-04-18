from django.db import models
from users.models import Users
from quizzes.models import Quiz, Question, Option
from django.core.exceptions import ValidationError

# Create your models here.


class Attempt(models.Model):
    user = models.ForeignKey(Users, on_delete=models.CASCADE, related_name="attempts")
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="attempts")
    score = models.IntegerField(default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.quiz.title}"


class Answer(models.Model):
    attempt = models.ForeignKey(
        Attempt, on_delete=models.CASCADE, related_name="answers"
    )
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE, related_name="answers"
    )
    selected_option = models.ForeignKey(
        Option, on_delete=models.CASCADE, related_name="answers"
    )

    class Meta:
        unique_together = ("attempt", "question")

    def clean(self):
        if self.question.quiz_id != self.attempt.quiz_id:
            raise ValidationError("Question does not belong to this quiz")

        if self.selected_option.question_id != self.question_id:
            raise ValidationError("Selected option does not belong to this question")

    def __str__(self):
        return f"{self.attempt} - {self.question_id} "
