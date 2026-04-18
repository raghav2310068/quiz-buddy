from django.db.models import Count
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Quiz
from .serializers import QuizListSerializer, QuizQuestionSerializer, QuizSerializer


class QuizViewSet(viewsets.ModelViewSet):
    queryset = (
        Quiz.objects.select_related("created_by")
        .prefetch_related("questions__options")
        .annotate(question_count=Count("questions"))
        .order_by("-created_at")
    )

    def get_serializer_class(self):
        if self.action == "list":
            return QuizListSerializer
        return QuizSerializer

    @action(detail=True, methods=["get"])
    def play(self, request, pk=None):
        quiz = self.get_object()
        serializer = QuizQuestionSerializer(
            quiz.questions.prefetch_related("options"),
            many=True,
        )
        return Response(
            {
                "id": quiz.id,
                "title": quiz.title,
                "description": quiz.description,
                "time_limit": quiz.time_limit,
                "questions": serializer.data,
            }
        )
