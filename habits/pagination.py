"""Пагинация списка привычек: по 5 записей на страницу."""

from rest_framework.pagination import LimitOffsetPagination


class HabitPagination(LimitOffsetPagination):
    """Пагинация limit/offset с лимитом по умолчанию 5 привычек."""

    default_limit = 5
    max_limit = 50
