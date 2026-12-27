"""Представления приложения habits."""

from rest_framework import generics, permissions, viewsets

from habits.models import Habit
from habits.permissions import IsOwner
from habits.serializers import HabitSerializer


class HabitViewSet(viewsets.ModelViewSet):
    """CRUD привычек текущего пользователя.

    Список, создание, просмотр, изменение и удаление доступны только для
    привычек, созданных самим пользователем. Список отдаётся с пагинацией
    limit/offset по 5 записей.
    """

    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user).order_by("id")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class PublicHabitListAPIView(generics.ListAPIView):
    """Список публичных привычек.

    GET /api/habits/public/ — доступен любому авторизованному пользователю,
    возвращает только чтение: редактировать и удалять чужие привычки нельзя.
    """

    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        return Habit.objects.filter(is_public=True).order_by("id")
