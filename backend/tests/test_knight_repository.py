from uuid import uuid4

import pytest

from app.domain.knight import Knight
from app.repositories.memory.knight_repository import (
    InMemoryKnightRepository
)


@pytest.fixture
def repository():
    return InMemoryKnightRepository()


@pytest.fixture
def knight():
    return Knight(
        uuid4(), "Shakespeare", "Famous Scholars", 6
    )


def test_save_knight(repository, knight):
    repository.save(knight)

    assert repository.get_by_id(knight.knight_id) == knight


def test_unknown_knight(repository):
    assert repository.get_by_id(uuid4()) is None


def test_empty_repository(repository):
    assert repository.get_all() == []


def test_get_all(repository, knight):
    repository.save(knight)

    assert repository.get_all() == [knight]


def test_find_by_name(repository, knight):
    repository.save(knight)

    assert repository.find_by_name("Shakespeare") == knight


def test_case_insensitive_name(repository, knight):
    repository.save(knight)

    assert repository.find_by_name("shakespeare") == knight


def test_unknown_name(repository):
    assert repository.find_by_name("Unknown") is None


def test_find_by_category(repository, knight):
    repository.save(knight)

    assert repository.find_by_category("Famous Scholars") == [knight]


def test_unknown_category(repository, knight):
    repository.save(knight)

    assert repository.find_by_category("Unknown") == []


def test_knight_without_category(repository):
    knight = Knight(uuid4(), "Example Knight")

    repository.save(knight)

    assert repository.find_by_category("Famous Scholars") == []
