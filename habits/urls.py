"""Маршруты приложения habits."""

from django.urls import path
from rest_framework.routers import DefaultRouter

from habits.views import HabitViewSet, PublicHabitListAPIView

router = DefaultRouter()
router.register("", HabitViewSet, basename="habit")

urlpatterns = [
    path("public/", PublicHabitListAPIView.as_view(), name="public-habits"),
] + router.urls
