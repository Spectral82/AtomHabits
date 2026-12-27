"""Валидаторы модели «Привычка» согласно заданию курсовой работы."""

from django.core.exceptions import ValidationError

MAX_EXECUTION_TIME = 120
MAX_PERIODICITY = 7


def validate_no_reward_with_related(attrs):
    """Нельзя одновременно указывать вознаграждение и связанную привычку."""
    if attrs.get("reward") and attrs.get("related_habit"):
        raise ValidationError(
            "Нельзя одновременно указывать вознаграждение и связанную привычку: "
            "заполните только одно из двух полей."
        )


def validate_execution_time(attrs):
    """Время выполнения должно быть не больше 120 секунд."""
    value = attrs.get("execution_time")
    if value is not None and value > MAX_EXECUTION_TIME:
        raise ValidationError(
            "Время выполнения привычки не должно превышать 120 секунд."
        )


def validate_related_habit_is_pleasant(attrs):
    """В связанные привычки могут попадать только приятные привычки."""
    related = attrs.get("related_habit")
    if related is not None and not related.is_pleasant:
        raise ValidationError(
            "В связанные привычки можно указывать только привычки "
            "с признаком приятной привычки."
        )


def validate_pleasant_has_no_reward(attrs):
    """У приятной привычки не может быть вознаграждения или связанной привычки."""
    if attrs.get("is_pleasant"):
        if attrs.get("reward"):
            raise ValidationError(
                "У приятной привычки не может быть вознаграждения."
            )
        if attrs.get("related_habit"):
            raise ValidationError(
                "У приятной привычки не может быть связанной привычки."
            )


def validate_periodicity(attrs):
    """Нельзя выполнять привычку реже, чем один раз в 7 дней."""
    value = attrs.get("periodicity")
    if value is None:
        return
    if value < 1 or value > MAX_PERIODICITY:
        raise ValidationError(
            "Нельзя выполнять привычку реже, чем один раз в 7 дней: "
            "периодичность должна быть от 1 до 7 дней."
        )


HABIT_VALIDATORS = (
    validate_no_reward_with_related,
    validate_execution_time,
    validate_related_habit_is_pleasant,
    validate_pleasant_has_no_reward,
    validate_periodicity,
)


def run_habit_validators(attrs):
    """Прогоняет данные привычки через все валидаторы по порядку."""
    for validator in HABIT_VALIDATORS:
        validator(attrs)
