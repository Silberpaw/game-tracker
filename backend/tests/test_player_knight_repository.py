from uuid import uuid4

import pytest

from app.domain.player_knight import PlayerKnight
from app.repositories.memory.player_knight_repository import (
    InMemoryPlayerKnightRepository
)


@pytest.fixture
def repository():
    return InMemoryPlayerKnightRepository()


@pytest.fixture
def player_knight():
    return PlayerKnight(uuid4(), uuid4(), uuid4())


def test_save(repository, player_knight):
    repository.save(player_knight)

    assert repository.get_by_id(
        player_knight.player_knight_id
    ) == player_knight


def test_unknown_id(repository):
    assert repository.get_by_id(uuid4()) is None


def test_get_all(repository, player_knight):
    repository.save(player_knight)

    assert repository.get_all() == [player_knight]


def test_find_by_player(repository, player_knight):
    repository.save(player_knight)

    assert repository.find_by_player(
        player_knight.player_id
    ) == [player_knight]


def test_find_by_knight(repository, player_knight):
    repository.save(player_knight)

    assert repository.find_by_knight(
        player_knight.knight_id
    ) == [player_knight]


def test_find_by_player_and_knight(repository, player_knight):
    repository.save(player_knight)

    assert repository.find_by_player_and_knight(
        player_knight.player_id,
        player_knight.knight_id
    ) == player_knight


def test_unknown_player_and_knight(repository):
    assert repository.find_by_player_and_knight(
        uuid4(), uuid4()
    ) is None


def test_duplicate_knight(repository, player_knight):
    repository.save(player_knight)

    duplicate = PlayerKnight(
        uuid4(),
        player_knight.player_id,
        player_knight.knight_id
    )

    with pytest.raises(ValueError):
        repository.save(duplicate)


def test_same_knight_different_players(repository, player_knight):
    repository.save(player_knight)

    second = PlayerKnight(
        uuid4(),
        uuid4(),
        player_knight.knight_id
    )

    repository.save(second)

    assert len(repository.find_by_knight(
        player_knight.knight_id
    )) == 2


def test_save_same_assignment_again(repository, player_knight):
    repository.save(player_knight)
    repository.save(player_knight)

    assert len(repository.get_all()) == 1
