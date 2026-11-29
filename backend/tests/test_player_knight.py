from dataclasses import replace
from uuid import uuid4

import pytest

from app.domain.player_knight import PlayerKnight


def test_create_valid_player_knight():
    player_knight_id = uuid4()
    player_id = uuid4()
    knight_id = uuid4()

    player_knight = PlayerKnight(
        player_knight_id,
        player_id,
        knight_id
    )

    assert player_knight.player_knight_id == player_knight_id
    assert player_knight.player_id == player_id
    assert player_knight.knight_id == knight_id


@pytest.mark.parametrize(
    "field",
    ["player_knight_id", "player_id", "knight_id"]
)
def test_invalid_ids(field):
    player_knight = PlayerKnight(
        uuid4(), uuid4(), uuid4()
    )

    with pytest.raises(ValueError):
        replace(player_knight, **{field: "invalid"})


def test_same_knight_different_players():
    knight_id = uuid4()

    first = PlayerKnight(
        uuid4(), uuid4(), knight_id
    )

    second = PlayerKnight(
        uuid4(), uuid4(), knight_id
    )

    assert first.knight_id == second.knight_id
    assert first.player_id != second.player_id
    assert first.player_knight_id != second.player_knight_id
