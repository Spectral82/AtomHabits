"""Сериализаторы приложения habits."""

from rest_framework import serializers

from habits.models import Habit
from habits.validators import run_habit_validators


class HabitSerializer(serializers.ModelSerializer):
    """Сериализатор привычек с валидациями из задания."""

    user = serializers.StringRelatedField(read_only=True)
    related_habit = serializers.PrimaryKeyRelatedField(
        queryset=Habit.objects.filter(is_pleasant=True),
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Habit
        fields = (
            "id",
            "user",
            "place",
            "time",
            "action",
            "is_pleasant",
            "related_habit",
            "periodicity",
            "reward",
            "execution_time",
            "is_public",
            "created_at",
        )
        read_only_fields = ("user", "created_at")

    def validate(self, attrs):
        if self.partial and self.instance is not None:
            merged = {
                "is_pleasant": self.instance.is_pleasant,
                "related_habit": self.instance.related_habit,
                "periodicity": self.instance.periodicity,
                "reward": self.instance.reward,
                "execution_time": self.instance.execution_time,
            }
            merged.update(attrs)
            if (
                merged.get("related_habit") is not None
                and self.instance.pk == merged["related_habit"].pk
            ):
                raise serializers.ValidationError(
                    "Привычка не может быть связана сама с собой."
                )
            run_habit_validators(merged)
        else:
            run_habit_validators(attrs)
        return attrs
