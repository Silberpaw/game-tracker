from uuid import uuid4
from dataclasses import FrozenInstanceError

import pytest

from app.domain.knight import Knight


def test_create_valid_knight():
    knight_id = uuid4()

    knight = Knight(
        knight_id=knight_id,
        name="Shakespeare",
        category="Scholars",
        base_stars=6
    )

    assert knight.knight_id == knight_id
    assert knight.name == "Shakespeare"
    assert knight.category == "Scholars"
    assert knight.base_stars == 6


def test_create_knight_without_optional_fields():
    knight = Knight(
        knight_id=uuid4(),
        name="Shakespeare"
    )

    assert knight.category is None
    assert knight.base_stars is None


def test_invalid_knight_id():
    with pytest.raises(ValueError):
        Knight(
            knight_id="invalid",
            name="Shakespeare"
        )


@pytest.mark.parametrize("name", [
    "",
    "   ",
    None,
    123
])
def test_invalid_name(name):
    with pytest.raises(ValueError):
        Knight(
            knight_id=uuid4(),
            name=name
        )


@pytest.mark.parametrize("category", [
    "",
    "   ",
    123
])
def test_invalid_category(category):
    with pytest.raises(ValueError):
        Knight(
            knight_id=uuid4(),
            name="Shakespeare",
            category=category
        )


@pytest.mark.parametrize("base_stars", [
    0,
    -1,
    2.5,
    True,
    "6"
])
def test_invalid_base_stars(base_stars):
    with pytest.raises(ValueError):
        Knight(
            knight_id=uuid4(),
            name="Shakespeare",
            base_stars=base_stars
        )


def test_knight_is_immutable():
    knight = Knight(
        knight_id=uuid4(),
        name="Shakespeare"
    )

    with pytest.raises(FrozenInstanceError):
        knight.name = "Vlad"