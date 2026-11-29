from uuid import uuid4
from dataclasses import replace

import pytest
from sqlalchemy.exc import IntegrityError

from app.domain.knight import Knight
from app.repositories.postgres import PostgresKnightRepository


@pytest.fixture
def repository(db_session):
    return PostgresKnightRepository(db_session)


def test_get_knight(repository, saved_knight):
    assert repository.get_by_id(
        saved_knight.knight_id
    ) == saved_knight


def test_get_unknown_knight(repository):
    assert repository.get_by_id(uuid4()) is None


def test_get_all_knights(repository, saved_knight):
    assert saved_knight in repository.get_all()


def test_find_by_name(repository, saved_knight):
    assert repository.find_by_name(
        "Shakespeare"
    ) == saved_knight


def test_find_case_insensitive(repository, saved_knight):
    assert repository.find_by_name(
        "shakespeare"
    ) == saved_knight


def test_find_unknown_name(repository):
    assert repository.find_by_name(
        "Unknown Knight"
    ) is None


def test_find_by_category(repository, saved_knight):
    assert saved_knight in repository.find_by_category(
        "Scholars"
    )


def test_find_unknown_category(repository):
    assert repository.find_by_category(
        "Unknown Category"
    ) == []


def test_update_knight(repository, saved_knight):
    updated = replace(
        saved_knight,
        category="Updated Category"
    )

    repository.save(updated)

    assert repository.get_by_id(
        updated.knight_id
    ) == updated


def test_knight_without_optional_fields(repository):
    knight = Knight(
        knight_id=uuid4(),
        name="Demo Knight"
    )

    repository.save(knight)

    assert repository.get_by_id(
        knight.knight_id
    ) == knight


def test_duplicate_knight_name(repository, saved_knight):
    duplicate = replace(
        saved_knight,
        knight_id=uuid4()
    )

    with pytest.raises(IntegrityError):
        repository.save(duplicate)