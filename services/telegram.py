"""Сервис отправки сообщений в Telegram через Bot API."""

import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def send_telegram_message(chat_id, text):
    """Отправляет сообщение пользователю Telegram.

    Возвращает True при успехе и False, если токен не задан или запрос
    завершился ошибкой — напоминания не должны ронять Celery-воркер.
    """
    if not settings.TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN не задан: сообщение не отправлено.")
        return False
    url = "https://api.telegram.org/bot{token}/sendMessage".format(
        token=settings.TELEGRAM_BOT_TOKEN
    )
    try:
        response = requests.post(
            url, json={"chat_id": chat_id, "text": text}, timeout=10
        )
        response.raise_for_status()
        return True
    except requests.RequestException as exc:
        logger.error("Ошибка отправки сообщения в Telegram: %s", exc)
        return False
