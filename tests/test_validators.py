"""Тесты валидаторов модели «Привычка»."""

import pytest
from django.core.exceptions import ValidationError

from habits.models import Habit
from habits.validators import run_habit_validators


def base_attrs():
    return {
        "is_pleasant": False,
        "related_habit": None,
        "periodicity": 1,
        "reward": None,
        "execution_time": 60,
    }


def test_valid_data_passes():
    run_habit_validators(base_attrs())


def test_reward_and_related_habit_together():
    attrs = base_attrs()
    attrs["reward"] = "Десерт"
    attrs["related_habit"] = Habit(place="дом", time="21:00", action="чай", is_pleasant=True, execution_time=60)
    with pytest.raises(ValidationError):
        run_habit_validators(attrs)


def test_execution_time_over_limit():
    attrs = base_attrs()
    attrs["execution_time"] = 121
    with pytest.raises(ValidationError):
        run_habit_validators(attrs)


def test_related_habit_must_be_pleasant():
    attrs = base_attrs()
    attrs["related_habit"] = Habit(place="дом", time="21:00", action="прочитать отчёт", is_pleasant=False, execution_time=60)
    with pytest.raises(ValidationError):
        run_habit_validators(attrs)


def test_pleasant_with_reward():
    attrs = base_attrs()
    attrs["is_pleasant"] = True
    attrs["reward"] = "Торт"
    with pytest.raises(ValidationError):
        run_habit_validators(attrs)


def test_pleasant_with_related_habit():
    attrs = base_attrs()
    attrs["is_pleasant"] = True
    attrs["related_habit"] = Habit(place="дом", time="21:00", action="чай", is_pleasant=True, execution_time=60)
    with pytest.raises(ValidationError):
        run_habit_validators(attrs)


@pytest.mark.parametrize("periodicity", [0, 8, 14])
def test_periodicity_out_of_range(periodicity):
    attrs = base_attrs()
    attrs["periodicity"] = periodicity
    with pytest.raises(ValidationError):
        run_habit_validators(attrs)


def test_valid_periodicity_edges():
    for value in (1, 7):
        attrs = base_attrs()
        attrs["periodicity"] = value
        run_habit_validators(attrs)
