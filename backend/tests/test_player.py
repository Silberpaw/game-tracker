from uuid import uuid4

import pytest

from app.domain.player import Player


def test_create_valid_player():
    player_id = uuid4()
    server_id = uuid4()

    player = Player(player_id, server_id, "DragonKnight")

    assert player.player_id == player_id
    assert player.server_id == server_id
    assert player.name == "DragonKnight"
    assert player.alliance_id is None


def test_create_player_with_alliance():
    alliance_id = uuid4()

    player = Player(
        uuid4(), uuid4(), "DragonKnight", alliance_id
    )

    assert player.alliance_id == alliance_id


def test_invalid_player_id():
    with pytest.raises(ValueError):
        Player("invalid", uuid4(), "DragonKnight")


def test_invalid_server_id():
    with pytest.raises(ValueError):
        Player(uuid4(), "invalid", "DragonKnight")


@pytest.mark.parametrize("name", ["", " ", None])
def test_invalid_player_name(name):
    with pytest.raises(ValueError):
        Player(uuid4(), uuid4(), name)


def test_invalid_alliance_id():
    with pytest.raises(ValueError):
        Player(uuid4(), uuid4(), "DragonKnight", "invalid")


def test_rename_player():
    player = Player(uuid4(), uuid4(), "OldName")

    updated = player.rename("NewName")

    assert updated.name == "NewName"
    assert updated.player_id == player.player_id
    assert player.name == "OldName"


def test_join_alliance():
    player = Player(uuid4(), uuid4(), "DragonKnight")
    alliance_id = uuid4()

    updated = player.join_alliance(alliance_id)

    assert updated.alliance_id == alliance_id
    assert player.alliance_id is None


def test_leave_alliance():
    player = Player(
        uuid4(), uuid4(), "DragonKnight", uuid4()
    )

    updated = player.leave_alliance()

    assert updated.alliance_id is None
    assert player.alliance_id is not None


def test_transfer_server():
    player = Player(
        uuid4(), uuid4(), "DragonKnight", uuid4()
    )

    new_server_id = uuid4()
    updated = player.transfer_server(new_server_id)

    assert updated.server_id == new_server_id
    assert updated.alliance_id is None
    assert updated.player_id == player.player_id


def test_rename_to_empty_name():
    player = Player(uuid4(), uuid4(), "DragonKnight")

    with pytest.raises(ValueError):
        player.rename("")


def test_join_invalid_alliance():
    player = Player(uuid4(), uuid4(), "DragonKnight")

    with pytest.raises(ValueError):
        player.join_alliance(None)


def test_transfer_to_invalid_server():
    player = Player(uuid4(), uuid4(), "DragonKnight")

    with pytest.raises(ValueError):
        player.transfer_server("invalid")
