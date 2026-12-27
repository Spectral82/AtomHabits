"""Представления приложения users."""

from rest_framework import generics, permissions

from users.models import User
from users.serializers import RegisterSerializer, UserSerializer


class RegisterView(generics.CreateAPIView):
    """Регистрация нового пользователя.

    POST /api/users/register/ — создаёт пользователя и возвращает его данные.
    """

    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class MeView(generics.RetrieveAPIView):
    """Информация о текущем пользователе.

    GET /api/users/me/ — возвращает профиль автора запроса.
    """

    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user
