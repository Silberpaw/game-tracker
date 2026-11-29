from uuid import uuid4

import pytest

from app.domain.server import Server
from app.domain.alliance import Alliance

from app.services.player_service import PlayerService

from app.repositories.memory.player_repository import (
    InMemoryPlayerRepository
)
from app.repositories.memory.server_repository import (
    InMemoryServerRepository
)
from app.repositories.memory.alliance_repository import (
    InMemoryAllianceRepository
)


@pytest.fixture
def server_repository():
    return InMemoryServerRepository()


@pytest.fixture
def alliance_repository():
    return InMemoryAllianceRepository()


@pytest.fixture
def service(server_repository, alliance_repository):

    return PlayerService(
        InMemoryPlayerRepository(),
        server_repository,
        alliance_repository
    )


@pytest.fixture
def server(server_repository):

    server = Server(
        server_id=uuid4(),
        number=326,
        prefix="MS",
        region="Europe"
    )

    server_repository.save(server)

    return server


@pytest.fixture
def second_server(server_repository):

    server = Server(
        server_id=uuid4(),
        number=215,
        prefix="MS",
        region="Europe"
    )

    server_repository.save(server)

    return server


@pytest.fixture
def alliance(alliance_repository, server):

    alliance = Alliance(
        alliance_id=uuid4(),
        server_id=server.server_id,
        name="Sunshine Kingdom",
        tag="SUN"
    )

    alliance_repository.save(alliance)

    return alliance


@pytest.fixture
def second_alliance(alliance_repository, second_server):

    alliance = Alliance(
        alliance_id=uuid4(),
        server_id=second_server.server_id,
        name="Moon Kingdom",
        tag="MON"
    )

    alliance_repository.save(alliance)

    return alliance


@pytest.fixture
def player(service, server, alliance):

    return service.create_player(
        server.server_id,
        "Little Sunshine",
        alliance.alliance_id
    )


def test_create_player(service, server):

    player = service.create_player(
        server.server_id,
        "Sunshine"
    )

    assert player.name == "Sunshine"
    assert player.server_id == server.server_id


def test_create_player_with_alliance(player, alliance):

    assert player.alliance_id == alliance.alliance_id


def test_create_player_without_alliance(service, server):

    player = service.create_player(
        server.server_id,
        "Sunshine"
    )

    assert player.alliance_id is None


def test_create_player_unknown_server(service):

    with pytest.raises(LookupError):
        service.create_player(
            uuid4(),
            "Sunshine"
        )


def test_create_player_unknown_alliance(service, server):

    with pytest.raises(LookupError):
        service.create_player(
            server.server_id,
            "Sunshine",
            uuid4()
        )


def test_create_player_wrong_alliance_server(
    service,
    server,
    second_alliance
):

    with pytest.raises(ValueError):
        service.create_player(
            server.server_id,
            "Sunshine",
            second_alliance.alliance_id
        )


def test_get_player(service, player):

    assert service.get_player(
        player.player_id
    ) == player


def test_get_unknown_player(service):

    with pytest.raises(LookupError):
        service.get_player(uuid4())


def test_get_all_players(service, player):

    assert service.get_all_players() == [player]


def test_players_are_sorted(service, server):

    service.create_player(server.server_id, "Zebra")
    service.create_player(server.server_id, "Alpha")
    service.create_player(server.server_id, "Moon")

    assert [
        player.name
        for player in service.get_all_players()
    ] == ["Alpha", "Moon", "Zebra"]


def test_get_players_by_server(service, player):

    assert service.get_players_by_server(
        player.server_id
    ) == [player]


def test_get_players_by_alliance(service, player):

    assert service.get_players_by_alliance(
        player.alliance_id
    ) == [player]


def test_search_player(service, player):

    assert service.search_players(
        "Sunshine"
    ) == [player]


def test_search_case_insensitive(service, player):

    assert service.search_players(
        "sunshine"
    ) == [player]


def test_search_empty_query(service, player):

    assert service.search_players("") == []


def test_search_unknown_player(service, player):

    assert service.search_players("Unknown") == []


def test_rename_player(service, player):

    updated = service.rename_player(
        player.player_id,
        "Golden Sunshine"
    )

    assert updated.name == "Golden Sunshine"

    assert service.get_player(
        player.player_id
    ) == updated


def test_rename_preserves_identity(service, player):

    updated = service.rename_player(
        player.player_id,
        "Golden Sunshine"
    )

    assert updated.player_id == player.player_id


def test_join_alliance(service, server, alliance):

    player = service.create_player(
        server.server_id,
        "Sunshine"
    )

    updated = service.join_alliance(
        player.player_id,
        alliance.alliance_id
    )

    assert updated.alliance_id == alliance.alliance_id


def test_join_unknown_alliance(service, player):

    with pytest.raises(LookupError):
        service.join_alliance(
            player.player_id,
            uuid4()
        )


def test_join_alliance_on_wrong_server(
    service,
    player,
    second_alliance
):

    with pytest.raises(ValueError):
        service.join_alliance(
            player.player_id,
            second_alliance.alliance_id
        )


def test_leave_alliance(service, player):

    updated = service.leave_alliance(
        player.player_id
    )

    assert updated.alliance_id is None

    assert service.get_player(
        player.player_id
    ) == updated


def test_transfer_player(service, player, second_server):

    updated = service.transfer_player(
        player.player_id,
        second_server.server_id
    )

    assert updated.server_id == second_server.server_id

    assert service.get_player(
        player.player_id
    ) == updated


def test_transfer_clears_alliance(
    service,
    player,
    second_server
):

    updated = service.transfer_player(
        player.player_id,
        second_server.server_id
    )

    assert updated.alliance_id is None


def test_transfer_preserves_identity(
    service,
    player,
    second_server
):

    updated = service.transfer_player(
        player.player_id,
        second_server.server_id
    )

    assert updated.player_id == player.player_id


def test_transfer_unknown_server(service, player):

    with pytest.raises(LookupError):
        service.transfer_player(
            player.player_id,
            uuid4()
        )


def test_transfer_to_same_server(service, player):

    updated = service.transfer_player(
        player.player_id,
        player.server_id
    )

    assert updated == player


def test_join_alliance_after_transfer(
    service,
    player,
    second_server,
    second_alliance
):

    service.transfer_player(
        player.player_id,
        second_server.server_id
    )

    updated = service.join_alliance(
        player.player_id,
        second_alliance.alliance_id
    )

    assert updated.alliance_id == second_alliance.alliance_id
    assert updated.player_id == player.player_id


def test_empty_player_count(service):

    assert service.get_player_count() == 0


def test_player_count(service, player):

    assert service.get_player_count() == 1


def test_server_player_count(service, player):

    assert service.get_server_player_count(
        player.server_id
    ) == 1


def test_alliance_player_count(service, player):

    assert service.get_alliance_player_count(
        player.alliance_id
    ) == 1


def test_alliance_count_after_leaving(service, player):

    alliance_id = player.alliance_id

    service.leave_alliance(player.player_id)

    assert service.get_alliance_player_count(
        alliance_id
    ) == 0


def test_same_name_different_players(service, server):

    first = service.create_player(
        server.server_id,
        "Sunshine"
    )

    second = service.create_player(
        server.server_id,
        "Sunshine"
    )

    assert first.player_id != second.player_id


@pytest.mark.parametrize("name", ["", "   ", None])
def test_invalid_player_name(service, server, name):

    with pytest.raises(ValueError):
        service.create_player(
            server.server_id,
            name
        )