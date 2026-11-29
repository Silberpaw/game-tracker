from uuid import uuid4

import pytest

from app.domain.player import Player
from app.repositories.memory.player_repository import (
    InMemoryPlayerRepository
)


@pytest.fixture
def repository():
    return InMemoryPlayerRepository()


@pytest.fixture
def player():
    return Player(
        uuid4(),
        uuid4(),
        "DragonKnight",
        uuid4()
    )


def test_save_player(repository, player):
    repository.save(player)

    assert repository.get_by_id(player.player_id) == player


def test_get_unknown_player(repository):
    assert repository.get_by_id(uuid4()) is None


def test_empty_repository(repository):
    assert repository.get_all() == []


def test_get_all_players(repository, player):
    second = Player(uuid4(), uuid4(), "SilverKnight")

    repository.save(player)
    repository.save(second)

    assert len(repository.get_all()) == 2


def test_find_by_server(repository, player):
    repository.save(player)

    second = Player(
        uuid4(),
        player.server_id,
        "SilverKnight"
    )

    repository.save(second)

    results = repository.find_by_server(player.server_id)

    assert len(results) == 2


def test_find_by_unknown_server(repository):
    assert repository.find_by_server(uuid4()) == []


def test_find_by_alliance(repository, player):
    repository.save(player)

    results = repository.find_by_alliance(player.alliance_id)

    assert results == [player]


def test_find_by_unknown_alliance(repository):
    assert repository.find_by_alliance(uuid4()) == []


def test_search_by_name(repository, player):
    repository.save(player)

    assert repository.search_by_name("DragonKnight") == [player]


def test_search_partial_name(repository, player):
    repository.save(player)

    assert repository.search_by_name("Dragon") == [player]


def test_search_case_insensitive(repository, player):
    repository.save(player)

    assert repository.search_by_name("dragonknight") == [player]


def test_search_unknown_name(repository, player):
    repository.save(player)

    assert repository.search_by_name("Unknown") == []


@pytest.mark.parametrize("query", ["", " "])
def test_search_empty_name(repository, player, query):
    repository.save(player)

    assert repository.search_by_name(query) == []


def test_update_player_name(repository, player):
    repository.save(player)

    updated = player.rename("NewName")

    repository.save(updated)

    assert repository.get_by_id(player.player_id) == updated
    assert repository.search_by_name("DragonKnight") == []
    assert repository.search_by_name("NewName") == [updated]
    assert len(repository.get_all()) == 1
