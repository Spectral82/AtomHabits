"""Общие фикстуры для тестов AtomHabits."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from habits.models import Habit


@pytest.fixture
def user(db):
    """Пользователь с заполненным telegram_id."""
    return get_user_model().objects.create_user(
        username="tester",
        email="tester@example.com",
        password="SuperPass123",
        telegram_id=123456789,
    )


@pytest.fixture
def other_user(db):
    """Второй пользователь — владелец публичных привычек."""
    return get_user_model().objects.create_user(
        username="other",
        email="other@example.com",
        password="OtherPass123",
        telegram_id=987654321,
    )


@pytest.fixture
def pleasant_habit(user):
    """Приятная привычка пользователя."""
    return Habit.objects.create(
        user=user,
        place="дом",
        time="21:00",
        action="выпить чай с мятой",
        is_pleasant=True,
        execution_time=60,
    )


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client
