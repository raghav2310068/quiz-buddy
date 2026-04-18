from django.utils import timezone
from rest_framework import serializers

from quizzes.models import Option, Quiz
from quizzes.serializers import QuizQuestionSerializer
from users.serializers import UserPublicSerializer
from .models import Answer, Attempt


class AttemptStartSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    quiz_id = serializers.IntegerField()

    def create(self, validated_data):
        return Attempt.objects.create(
            user_id=validated_data["user_id"],
            quiz_id=validated_data["quiz_id"],
        )


class AnswerSubmitSerializer(serializers.Serializer):
    question_id = serializers.IntegerField()
    selected_option_id = serializers.IntegerField()


class AttemptSubmitSerializer(serializers.Serializer):
    answers = AnswerSubmitSerializer(many=True)

    def validate(self, attrs):
        attempt = self.context["attempt"]
        if attempt.completed_at:
            raise serializers.ValidationError(
                "This attempt has already been submitted."
            )

        quiz_question_ids = set(attempt.quiz.questions.values_list("id", flat=True))
        submitted_question_ids = [answer["question_id"] for answer in attrs["answers"]]

        if set(submitted_question_ids) != quiz_question_ids:
            raise serializers.ValidationError(
                "Submit one answer for every quiz question."
            )
        if len(submitted_question_ids) != len(set(submitted_question_ids)):
            raise serializers.ValidationError("Duplicate answers are not allowed.")

        option_map = {
            option.id: option
            for option in Option.objects.filter(question_id__in=quiz_question_ids)
        }
        for answer in attrs["answers"]:
            option = option_map.get(answer["selected_option_id"])
            if option is None or option.question_id != answer["question_id"]:
                raise serializers.ValidationError(
                    "Selected option must belong to the submitted question."
                )

        attrs["option_map"] = option_map
        return attrs

    def save(self, **kwargs):
        attempt = self.context["attempt"]
        option_map = self.validated_data["option_map"]
        answer_rows = []
        score = 0

        for answer in self.validated_data["answers"]:
            option = option_map[answer["selected_option_id"]]
            if option.is_correct:
                score += 1
            answer_rows.append(
                Answer(
                    attempt=attempt,
                    question_id=answer["question_id"],
                    selected_option=option,
                )
            )

        Answer.objects.bulk_create(answer_rows)
        attempt.score = score
        attempt.completed_at = timezone.now()
        attempt.save(update_fields=["score", "completed_at"])
        return attempt


class AttemptSerializer(serializers.ModelSerializer):
    user = UserPublicSerializer(read_only=True)
    quiz = serializers.PrimaryKeyRelatedField(queryset=Quiz.objects.all())
    questions = serializers.SerializerMethodField()

    class Meta:
        model = Attempt
        fields = [
            "id",
            "user",
            "quiz",
            "score",
            "started_at",
            "completed_at",
            "questions",
        ]

    def get_questions(self, obj):
        if obj.completed_at:
            return []
        questions = obj.quiz.questions.prefetch_related("options")
        return QuizQuestionSerializer(questions, many=True).data


class AnswerResultSerializer(serializers.ModelSerializer):
    question_text = serializers.CharField(
        source="question.question_text", read_only=True
    )
    selected_option_text = serializers.CharField(
        source="selected_option.option", read_only=True
    )
    is_correct = serializers.BooleanField(
        source="selected_option.is_correct", read_only=True
    )

    class Meta:
        model = Answer
        fields = [
            "id",
            "question",
            "question_text",
            "selected_option",
            "selected_option_text",
            "is_correct",
        ]


class AttemptResultSerializer(serializers.ModelSerializer):
    user = UserPublicSerializer(read_only=True)
    quiz = serializers.StringRelatedField(read_only=True)
    total_questions = serializers.IntegerField(read_only=True)
    answers = AnswerResultSerializer(many=True, read_only=True)

    class Meta:
        model = Attempt
        fields = [
            "id",
            "user",
            "quiz",
            "score",
            "total_questions",
            "started_at",
            "completed_at",
            "answers",
        ]
