"""Модели приложения users."""

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Пользователь трекера привычек.

    Дополнительно к стандартным полям хранит уникальный email и
    идентификатор чата Telegram, куда бот отправляет напоминания.
    """

    email = models.EmailField("Почта", unique=True)
    telegram_id = models.BigIntegerField(
        "ID Telegram", null=True, blank=True, unique=True
    )

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
