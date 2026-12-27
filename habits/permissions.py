"""Права доступа приложения habits."""

from rest_framework import permissions


class IsOwner(permissions.BasePermission):
    """Разрешает действия над объектом только его создателю."""

    message = "Редактировать и удалять можно только свои привычки."

    def has_object_permission(self, request, view, obj):
        return obj.user == request.user
