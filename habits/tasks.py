"""Celery-задачи напоминаний о привычках."""

from datetime import date

from django.utils import timezone

from config.celery import app
from habits.models import Habit
from services.telegram import send_telegram_message

EPOCH_DATE = date(2024, 1, 1)


def build_reminder_text(habit):
    """Собирает текст напоминания для отправки в Telegram."""
    text = (
        "Напоминание о привычке!\n"
        "Действие: {action}\n"
        "Место: {place}\n"
        "Время: {time}".format(
            action=habit.action,
            place=habit.place,
            time=habit.time.strftime("%H:%M"),
        )
    )
    if habit.related_habit:
        text += "\nПосле выполнения вас ждёт: " + habit.related_habit.action
    elif habit.reward:
        text += "\nВознаграждение: " + habit.reward
    return text


@app.task(name="habits.tasks.send_reminders")
def send_reminders(now=None):
    """Раз в минуту рассылает напоминания по расписанию привычек.

    Для каждой полезной привычки проверяет: совпадает ли текущая минута
    со временем выполнения и не истекла ли периодичность. Сообщение
    отправляется в Telegram через сервис рассылки.
    """
    if now is None:
        now = timezone.localtime()

    habits = Habit.objects.select_related("user", "related_habit").filter(
        is_pleasant=False, user__telegram_id__isnull=False
    )
    sent_ids = []
    for habit in habits:
        if habit.time.strftime("%H:%M") != now.strftime("%H:%M"):
            continue
        days_since_epoch = (now.date() - EPOCH_DATE).days
        if days_since_epoch % max(habit.periodicity, 1) != 0:
            continue
        send_telegram_message(habit.user.telegram_id, build_reminder_text(habit))
        sent_ids.append(habit.id)
    return sent_ids
