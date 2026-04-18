from rest_framework import serializers

from users.serializers import UserPublicSerializer
from .models import Option, Question, Quiz


class OptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Option
        fields = ["id", "option", "is_correct"]


class QuestionSerializer(serializers.ModelSerializer):
    options = OptionSerializer(many=True)

    class Meta:
        model = Question
        fields = ["id", "question_text", "question_type", "options"]

    def validate(self, attrs):
        options = attrs.get("options", [])
        question_type = attrs.get("question_type")
        correct_count = sum(1 for option in options if option.get("is_correct"))

        if question_type == "mcq" and len(options) < 2:
            raise serializers.ValidationError("MCQ questions need at least 2 options.")
        if question_type == "true_false" and len(options) != 2:
            raise serializers.ValidationError(
                "True/false questions need exactly 2 options."
            )
        if correct_count != 1:
            raise serializers.ValidationError(
                "Each question must have exactly one correct option."
            )

        return attrs


class QuizListSerializer(serializers.ModelSerializer):
    created_by = UserPublicSerializer(read_only=True)
    question_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Quiz
        fields = [
            "id",
            "title",
            "description",
            "time_limit",
            "created_by",
            "created_at",
            "question_count",
        ]


class QuizSerializer(serializers.ModelSerializer):
    created_by = UserPublicSerializer(read_only=True)
    created_by_id = serializers.IntegerField(write_only=True)
    questions = QuestionSerializer(many=True)

    class Meta:
        model = Quiz
        fields = [
            "id",
            "title",
            "description",
            "time_limit",
            "created_by",
            "created_by_id",
            "created_at",
            "questions",
        ]
        read_only_fields = ["created_at"]

    def validate_questions(self, value):
        if not value:
            raise serializers.ValidationError("Quiz needs at least one question.")
        return value

    def create(self, validated_data):
        questions_data = validated_data.pop("questions")
        quiz = Quiz.objects.create(**validated_data)
        self._save_questions(quiz, questions_data)
        return quiz

    def update(self, instance, validated_data):
        questions_data = validated_data.pop("questions", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if questions_data is not None:
            instance.questions.all().delete()
            self._save_questions(instance, questions_data)

        return instance

    def _save_questions(self, quiz, questions_data):
        for question_data in questions_data:
            options_data = question_data.pop("options")
            question = Question.objects.create(quiz=quiz, **question_data)
            Option.objects.bulk_create(
                [
                    Option(question=question, **option_data)
                    for option_data in options_data
                ]
            )


class QuizQuestionSerializer(serializers.ModelSerializer):
    options = serializers.SerializerMethodField()

    class Meta:
        model = Question
        fields = ["id", "question_text", "question_type", "options"]

    def get_options(self, obj):
        return [
            {"id": option.id, "option": option.option} for option in obj.options.all()
        ]
