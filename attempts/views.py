from django.db.models import Count
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Attempt
from .serializers import (
    AttemptResultSerializer,
    AttemptSerializer,
    AttemptStartSerializer,
    AttemptSubmitSerializer,
)


class AttemptViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = (
        Attempt.objects.select_related("user", "quiz")
        .prefetch_related("answers__question", "answers__selected_option")
        .annotate(total_questions=Count("quiz__questions"))
        .order_by("-started_at")
    )

    def get_serializer_class(self):
        if self.action in ["retrieve", "result"]:
            return AttemptResultSerializer
        return AttemptSerializer

    @action(detail=False, methods=["post"])
    def start(self, request):
        serializer = AttemptStartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        attempt = serializer.save()
        return Response(AttemptSerializer(attempt).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        attempt = self.get_object()
        serializer = AttemptSubmitSerializer(
            data=request.data,
            context={"attempt": attempt},
        )
        serializer.is_valid(raise_exception=True)
        attempt = serializer.save()
        return Response(
            AttemptResultSerializer(attempt).data, status=status.HTTP_200_OK
        )

    @action(detail=True, methods=["get"])
    def result(self, request, pk=None):
        return Response(AttemptResultSerializer(self.get_object()).data)
