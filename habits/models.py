"""Модели приложения habits."""

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from habits.validators import run_habit_validators


class Habit(models.Model):
    """Привычка пользователя.

    Полезная привычка — действие, за выполнение которого пользователь
    получает вознаграждение (текст или приятную привычку в поле
    related_habit). Приятная привычка сама по себе служит вознаграждением
    и не может иметь ни вознаграждения, ни связанной привычки.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="habits",
        verbose_name="Создатель привычки",
    )
    place = models.CharField("Место", max_length=255)
    time = models.TimeField("Время выполнения")
    action = models.CharField("Действие", max_length=255)
    is_pleasant = models.BooleanField(
        "Признак приятной привычки", default=False
    )
    related_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="used_as_reward",
        verbose_name="Связанная привычка",
    )
    periodicity = models.PositiveSmallIntegerField(
        "Периодичность в днях",
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(7)],
    )
    reward = models.CharField("Вознаграждение", max_length=255, null=True, blank=True)
    execution_time = models.PositiveSmallIntegerField(
        "Время на выполнение, секунды",
        validators=[MinValueValidator(1), MaxValueValidator(120)],
    )
    is_public = models.BooleanField("Признак публичности", default=False)
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)

    class Meta:
        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"
        ordering = ("id",)

    def clean(self):
        attrs = {
            "is_pleasant": self.is_pleasant,
            "related_habit": self.related_habit,
            "periodicity": self.periodicity,
            "reward": self.reward,
            "execution_time": self.execution_time,
        }
        run_habit_validators(attrs)
        if self.related_habit and self.pk and self.related_habit.pk == self.pk:
            raise ValidationError("Привычка не может быть связана сама с собой.")

    def __str__(self):
        return "{} в {} ({})".format(self.action, self.time.strftime("%H:%M"), self.user)
