"""Конфигурация приложения habits."""

from django.apps import AppConfig


class HabitsConfig(AppConfig):
    """Настройки приложения привычек."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "habits"
    verbose_name = "Привычки"
