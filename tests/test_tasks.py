"""Тесты Celery-задач и сервиса Telegram."""

from datetime import datetime

import requests
from django.utils import timezone

from habits import tasks
from habits.models import Habit
from services import telegram as telegram_service

NOW = timezone.make_aware(datetime(2025, 1, 1, 8, 0, 0))
HABIT_TIME = NOW.time().replace(second=0, microsecond=0)


def make_habit(user, **overrides):
    data = {
        "user": user,
        "place": "парк",
        "time": HABIT_TIME,
        "action": "прогулка",
        "is_pleasant": False,
        "periodicity": 1,
        "execution_time": 60,
    }
    data.update(overrides)
    return Habit.objects.create(**data)


def test_reminder_sent_for_daily_habit(user, monkeypatch):
    make_habit(user)
    sent = []
    monkeypatch.setattr(
        tasks,
        "send_telegram_message",
        lambda chat_id, text: sent.append((chat_id, text)) or True,
    )
    result = tasks.send_reminders(now=NOW)
    assert len(sent) == 1
    assert sent[0][0] == user.telegram_id
    assert "прогулка" in sent[0][1]
    assert result == [Habit.objects.first().id]


def test_reminder_skips_wrong_time(user, monkeypatch):
    make_habit(user, time="09:00")
    sent = []
    monkeypatch.setattr(
        tasks, "send_telegram_message", lambda chat_id, text: sent.append(chat_id) or True
    )
    tasks.send_reminders(now=NOW)
    assert sent == []


def test_reminder_respects_periodicity(user, monkeypatch):
    # 2025-01-01 отстоит от 2024-01-01 на 365 дней: для периодичности 2 и 7 напоминание не наступает
    make_habit(user, periodicity=2)
    make_habit(user, action="вторая", periodicity=7)
    sent = []
    monkeypatch.setattr(
        tasks, "send_telegram_message", lambda chat_id, text: sent.append(chat_id) or True
    )
    tasks.send_reminders(now=NOW)
    assert sent == []


def test_reminder_skips_pleasant_habit(user, monkeypatch):
    make_habit(user, is_pleasant=True)
    sent = []
    monkeypatch.setattr(
        tasks, "send_telegram_message", lambda chat_id, text: sent.append(chat_id) or True
    )
    tasks.send_reminders(now=NOW)
    assert sent == []


def test_reminder_skips_user_without_telegram_id(user, monkeypatch):
    make_habit(user)
    user.telegram_id = None
    user.save()
    sent = []
    monkeypatch.setattr(
        tasks, "send_telegram_message", lambda chat_id, text: sent.append(chat_id) or True
    )
    tasks.send_reminders(now=NOW)
    assert sent == []


def test_reminder_mentions_reward(user, monkeypatch):
    make_habit(user, reward="шоколад")
    sent = []
    monkeypatch.setattr(
        tasks, "send_telegram_message", lambda chat_id, text: sent.append(text) or True
    )
    tasks.send_reminders(now=NOW)
    assert "шоколад" in sent[0]


def test_reminder_mentions_related_habit(user, monkeypatch):
    pleasant = Habit.objects.create(
        user=user,
        place="дом",
        time="21:00",
        action="ванна с пеной",
        is_pleasant=True,
        execution_time=60,
    )
    make_habit(user, related_habit=pleasant)
    sent = []
    monkeypatch.setattr(
        tasks, "send_telegram_message", lambda chat_id, text: sent.append(text) or True
    )
    tasks.send_reminders(now=NOW)
    assert "ванна с пеной" in sent[0]


def test_telegram_message_success(user, monkeypatch):
    calls = {}
    monkeypatch.setattr(telegram_service.settings, "TELEGRAM_BOT_TOKEN", "TEST-TOKEN")

    class FakeResponse:
        def raise_for_status(self):
            return None

    def fake_post(url, json=None, timeout=None):
        calls["url"] = url
        calls["json"] = json
        return FakeResponse()

    monkeypatch.setattr(telegram_service.requests, "post", fake_post)
    assert telegram_service.send_telegram_message(1, "Привет") is True
    assert "TEST-TOKEN" in calls["url"]
    assert calls["json"] == {"chat_id": 1, "text": "Привет"}


def test_telegram_message_handles_error(user, monkeypatch):
    monkeypatch.setattr(telegram_service.settings, "TELEGRAM_BOT_TOKEN", "TEST-TOKEN")

    def failing_post(url, json=None, timeout=None):
        raise requests.RequestException("сеть недоступна")

    monkeypatch.setattr(telegram_service.requests, "post", failing_post)
    assert telegram_service.send_telegram_message(1, "Привет") is False


def test_telegram_message_without_token(user, monkeypatch):
    monkeypatch.setattr(telegram_service.settings, "TELEGRAM_BOT_TOKEN", "")
    assert telegram_service.send_telegram_message(1, "Привет") is False
