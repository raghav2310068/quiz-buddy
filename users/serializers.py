from django.contrib.auth.hashers import check_password, make_password
from rest_framework import serializers

from .models import Users


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = Users
        fields = ["id", "name", "email", "username", "password", "role"]

    def create(self, validated_data):
        validated_data["password"] = make_password(validated_data["password"])
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if "password" in validated_data:
            validated_data["password"] = make_password(validated_data["password"])
        return super().update(instance, validated_data)


class UserPublicSerializer(serializers.ModelSerializer):
    class Meta:
        model = Users
        fields = ["id", "name", "email", "username", "role"]


class LoginSerializer(serializers.ModelSerializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        try:
            user = Users.objects.get(username=attrs["username"])
        except Users.DoesNotExist as exc:
            raise serializers.ValidationError("Invalid username and password")

        if not check_password(attrs["password"], user.password):
            raise serializers.ValidationError("invalid username or password")

        attrs["user"] = user
        return attrs
