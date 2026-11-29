from dataclasses import replace, FrozenInstanceError
from datetime import datetime, UTC
from uuid import uuid4

import pytest

from app.domain.player_snapshot import PlayerSnapshot


@pytest.fixture
def snapshot():
    return PlayerSnapshot(
        snapshot_id=uuid4(),
        player_id=uuid4(),
        server_id=uuid4(),
        player_name="DragonKnight",
        state_power=17_600_000_000,
        recorded_at=datetime.now(UTC),
        alliance_id=uuid4(),
        vip_level=12,
        rank=5
    )


def test_create_valid_snapshot(snapshot):
    assert snapshot.player_name == "DragonKnight"
    assert snapshot.state_power == 17_600_000_000
    assert snapshot.vip_level == 12
    assert snapshot.rank == 5


def test_optional_values(snapshot):
    updated = replace(
        snapshot,
        alliance_id=None,
        vip_level=None,
        rank=None
    )

    assert updated.alliance_id is None
    assert updated.vip_level is None
    assert updated.rank is None


@pytest.mark.parametrize(
    "field",
    ["snapshot_id", "player_id", "server_id", "alliance_id"]
)
def test_invalid_ids(snapshot, field):
    with pytest.raises(ValueError):
        replace(snapshot, **{field: "invalid"})


@pytest.mark.parametrize("name", ["", " ", None])
def test_invalid_player_name(snapshot, name):
    with pytest.raises(ValueError):
        replace(snapshot, player_name=name)


@pytest.mark.parametrize("power", [-1, 1.5, "1000", True, None])
def test_invalid_state_power(snapshot, power):
    with pytest.raises(ValueError):
        replace(snapshot, state_power=power)


def test_zero_state_power(snapshot):
    updated = replace(snapshot, state_power=0)

    assert updated.state_power == 0


@pytest.mark.parametrize("vip", [-1, 1.5, "12", True])
def test_invalid_vip_level(snapshot, vip):
    with pytest.raises(ValueError):
        replace(snapshot, vip_level=vip)


def test_zero_vip_level(snapshot):
    updated = replace(snapshot, vip_level=0)

    assert updated.vip_level == 0


@pytest.mark.parametrize("rank", [0, -1, 1.5, "5", True])
def test_invalid_rank(snapshot, rank):
    with pytest.raises(ValueError):
        replace(snapshot, rank=rank)


def test_invalid_recording_date(snapshot):
    with pytest.raises(ValueError):
        replace(snapshot, recorded_at="2026-11-29")


def test_missing_timezone(snapshot):
    with pytest.raises(ValueError):
        replace(snapshot, recorded_at=datetime(2026, 11, 29))


def test_snapshot_is_immutable(snapshot):
    with pytest.raises(FrozenInstanceError):
        snapshot.state_power = 20_000_000_000
