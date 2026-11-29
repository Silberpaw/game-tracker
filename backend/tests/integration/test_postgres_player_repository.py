from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError

from app.domain.player import Player
from app.repositories.postgres import PostgresPlayerRepository


@pytest.fixture
def repository(db_session):
    return PostgresPlayerRepository(db_session)


def test_get_player(repository, saved_player):
    assert repository.get_by_id(
        saved_player.player_id
    ) == saved_player


def test_get_unknown_player(repository):
    assert repository.get_by_id(uuid4()) is None


def test_get_all_players(repository, saved_player):
    assert saved_player in repository.get_all()


def test_find_by_server(repository, saved_player):
    assert saved_player in repository.find_by_server(
        saved_player.server_id
    )


def test_find_by_alliance(repository, saved_player):
    assert saved_player in repository.find_by_alliance(
        saved_player.alliance_id
    )


def test_search_by_name(repository, saved_player):
    assert saved_player in repository.search_by_name(
        "Sunshine"
    )


def test_search_case_insensitive(repository, saved_player):
    assert saved_player in repository.search_by_name(
        "sunshine"
    )


def test_search_empty_name(repository):
    assert repository.search_by_name("") == []


def test_search_whitespace(repository):
    assert repository.search_by_name("   ") == []


def test_search_no_results(repository):
    assert repository.search_by_name(
        "UnknownPlayer"
    ) == []


def test_rename_player(repository, saved_player):
    updated = saved_player.rename("New Sunshine")

    repository.save(updated)

    assert repository.get_by_id(
        updated.player_id
    ) == updated


def test_leave_alliance(repository, saved_player):
    updated = saved_player.leave_alliance()

    repository.save(updated)

    result = repository.get_by_id(updated.player_id)

    assert result.alliance_id is None


def test_player_without_alliance(repository, saved_server):
    player = Player(
        player_id=uuid4(),
        server_id=saved_server.server_id,
        name="Independent Player"
    )

    repository.save(player)

    assert repository.get_by_id(
        player.player_id
    ) == player


def test_invalid_server(repository):
    player = Player(
        player_id=uuid4(),
        server_id=uuid4(),
        name="Invalid Player"
    )

    with pytest.raises(IntegrityError):
        repository.save(player)


def test_invalid_alliance(repository, saved_server):
    player = Player(
        player_id=uuid4(),
        server_id=saved_server.server_id,
        name="Invalid Player",
        alliance_id=uuid4()
    )

    with pytest.raises(IntegrityError):
        repository.save(player)