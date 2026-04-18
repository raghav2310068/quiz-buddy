from django.shortcuts import render
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Users
from .serializers import LoginSerializer, UserPublicSerializer, UserSerializer


# Create your views here.
class UserViewSet(viewsets.ModelViewSet):
    queryset = Users.objects.all().order_by("id")

    def get_serializer_class(self):
        if self.action in ["list", "retrieve", "login"]:
            return UserPublicSerializer
        return UserSerializer

    @action(detail=False, methods=["post"])
    def login(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data("user")
        return Response(UserPublicSerializer(user).data, status=status.HTTP_200_OK)
