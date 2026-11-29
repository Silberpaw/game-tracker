from uuid import uuid4
from dataclasses import replace

import pytest
from sqlalchemy.exc import IntegrityError

from app.domain.player_knight import PlayerKnight
from app.repositories.postgres import PostgresPlayerKnightRepository


@pytest.fixture
def repository(db_session):
    return PostgresPlayerKnightRepository(db_session)


def test_get_player_knight(repository, saved_player_knight):
    assert repository.get_by_id(
        saved_player_knight.player_knight_id
    ) == saved_player_knight


def test_get_unknown_player_knight(repository):
    assert repository.get_by_id(uuid4()) is None


def test_get_all(repository, saved_player_knight):
    assert saved_player_knight in repository.get_all()


def test_find_by_player(repository, saved_player_knight):
    assert saved_player_knight in repository.find_by_player(
        saved_player_knight.player_id
    )


def test_find_by_knight(repository, saved_player_knight):
    assert saved_player_knight in repository.find_by_knight(
        saved_player_knight.knight_id
    )


def test_find_by_player_and_knight(
    repository,
    saved_player_knight
):
    result = repository.find_by_player_and_knight(
        saved_player_knight.player_id,
        saved_player_knight.knight_id
    )

    assert result == saved_player_knight


def test_find_unknown_combination(repository):
    assert repository.find_by_player_and_knight(
        uuid4(), uuid4()
    ) is None


def test_duplicate_player_knight(
    repository,
    saved_player_knight
):
    duplicate = replace(
        saved_player_knight,
        player_knight_id=uuid4()
    )

    with pytest.raises(ValueError):
        repository.save(duplicate)


def test_save_same_player_knight(
    repository,
    saved_player_knight
):
    repository.save(saved_player_knight)

    result = repository.find_by_player(
        saved_player_knight.player_id
    )

    assert len(result) == 1


def test_invalid_player(repository, saved_knight):
    player_knight = PlayerKnight(
        player_knight_id=uuid4(),
        player_id=uuid4(),
        knight_id=saved_knight.knight_id
    )

    with pytest.raises(IntegrityError):
        repository.save(player_knight)


def test_invalid_knight(repository, saved_player):
    player_knight = PlayerKnight(
        player_knight_id=uuid4(),
        player_id=saved_player.player_id,
        knight_id=uuid4()
    )

    with pytest.raises(IntegrityError):
        repository.save(player_knight)