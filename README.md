# AtomHabits — трекер полезных привычек

Бэкенд SPA-приложения по мотивам книги Джеймса Клира «Атомные привычки».
Учебный курсовой проект: Django + DRF + Celery + Telegram.

## Возможности

- Регистрация и авторизация по JWT (simplejwt).
- CRUD привычек текущего пользователя: `/api/habits/`.
- Список публичных привычек (только чтение): `/api/habits/public/`.
- Пагинация limit/offset по 5 привычек на страницу.
- Валидации: нельзя одновременно указывать вознаграждение и связанную
  привычку; время выполнения — не больше 120 секунд; связанными могут
  быть только приятные привычки; у приятной привычки нет вознаграждения
  и связанной привычки; периодичность — от 1 до 7 дней.
- Celery-задача `send_reminders` раз в минуту рассылает напоминания
  в Telegram по расписанию привычек.
- Документация: Swagger на `/api/docs/`, OpenAPI-схема на `/api/schema/`.
- CORS настраивается через переменные окружения.

## Запуск

```bash
pip install -r requirements.txt
cp .env.template .env        # заполните SECRET_KEY и TELEGRAM_BOT_TOKEN
python manage.py migrate
python manage.py runserver
```

Задачи напоминаний:

```bash
redis-server               # или docker run -d -p 6379:6379 redis
celery -A config worker -l INFO -P solo
celery -A config beat -l INFO
```

Тесты и покрытие:

```bash
pytest
```

Чтобы получать напоминания, укажите пользователю поле telegram_id
(узнать его можно в ответе `https://api.telegram.org/bot<ТОКЕН>/getUpdates`
после отправки боту любого сообщения).
