"""Тесты API: регистрация, авторизация, CRUD, пагинация, права доступа."""

from rest_framework import status

from habits.models import Habit

REGISTER_URL = "/api/users/register/"
TOKEN_URL = "/api/users/token/"
HABITS_URL = "/api/habits/"
PUBLIC_URL = "/api/habits/public/"


def habit_payload(**overrides):
    data = {
        "place": "парк",
        "time": "07:30",
        "action": "утренняя зарядка",
        "is_pleasant": False,
        "periodicity": 1,
        "reward": "ароматный кофе",
        "execution_time": 60,
        "is_public": False,
    }
    data.update(overrides)
    return data


def test_registration(api_client, db):
    payload = {
        "username": "newuser",
        "email": "new@example.com",
        "password": "StrongPass123",
        "telegram_id": 111,
    }
    response = api_client.post(REGISTER_URL, payload, format="json")
    assert response.status_code == status.HTTP_201_CREATED


def test_authorization_jwt(api_client, db):
    payload = {
        "username": "jwuser",
        "email": "jwt@example.com",
        "password": "StrongPass123",
    }
    api_client.post(REGISTER_URL, payload, format="json")
    response = api_client.post(
        TOKEN_URL, {"username": "jwuser", "password": "StrongPass123"}, format="json"
    )
    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.data and "refresh" in response.data


def test_list_returns_only_own_habits(auth_client, user, other_user):
    Habit.objects.create(
        user=user, place="дом", time="08:00", action="своё", execution_time=60
    )
    Habit.objects.create(
        user=other_user, place="дом", time="09:00", action="чужое", execution_time=60
    )
    response = auth_client.get(HABITS_URL)
    assert response.status_code == status.HTTP_200_OK
    actions = [item["action"] for item in response.data["results"]]
    assert actions == ["своё"]


def test_create_habit(auth_client):
    response = auth_client.post(HABITS_URL, habit_payload(), format="json")
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["user"] == "tester"


def test_update_and_delete_own_habit(auth_client, user):
    habit = Habit.objects.create(
        user=user, place="дом", time="08:00", action="читать", execution_time=60
    )
    response = auth_client.patch(
        HABITS_URL + f"{habit.id}/", {"action": "писать"}, format="json"
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.data["action"] == "писать"
    delete_response = auth_client.delete(HABITS_URL + f"{habit.id}/")
    assert delete_response.status_code == status.HTTP_204_NO_CONTENT


def test_cannot_edit_foreign_habit(auth_client, other_user):
    habit = Habit.objects.create(
        user=other_user, place="дом", time="08:00", action="чужое", execution_time=60
    )
    response = auth_client.patch(
        HABITS_URL + f"{habit.id}/", {"action": "взломано"}, format="json"
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_public_habits_list(auth_client, other_user):
    Habit.objects.create(
        user=other_user,
        place="зал",
        time="18:00",
        action="публичная привычка",
        execution_time=60,
        is_public=True,
    )
    Habit.objects.create(
        user=other_user,
        place="зал",
        time="19:00",
        action="приватная привычка",
        execution_time=60,
    )
    response = auth_client.get(PUBLIC_URL)
    assert response.status_code == status.HTTP_200_OK
    actions = [item["action"] for item in response.data]
    assert actions == ["публичная привычка"]


def test_public_list_requires_authentication(api_client, db):
    response = api_client.get(PUBLIC_URL)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_pagination_five_per_page(auth_client, user):
    for index in range(7):
        Habit.objects.create(
            user=user,
            place="дом",
            time="08:00",
            action="привычка-{}".format(index),
            execution_time=60,
        )
    response = auth_client.get(HABITS_URL)
    assert response.data["count"] == 7
    assert len(response.data["results"]) == 5
    limited = auth_client.get(HABITS_URL, {"limit": 2, "offset": 5})
    assert len(limited.data["results"]) == 2
    assert limited.data["count"] == 7


def test_api_rejects_reward_with_related_habit(auth_client, pleasant_habit):
    payload = habit_payload(reward="Торт", related_habit=pleasant_habit.id)
    response = auth_client.post(HABITS_URL, payload, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_api_rejects_long_execution_time(auth_client):
    payload = habit_payload(execution_time=180)
    response = auth_client.post(HABITS_URL, payload, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST
