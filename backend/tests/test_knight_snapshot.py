from dataclasses import replace, FrozenInstanceError
from datetime import datetime, UTC
from uuid import uuid4

import pytest

from app.domain.knight_snapshot import KnightSnapshot
from app.domain.knight_tier import KnightTier


@pytest.fixture
def snapshot():
    return KnightSnapshot(
        snapshot_id=uuid4(),
        player_knight_id=uuid4(),
        recorded_at=datetime.now(UTC),
        knight_power=1_650_000_000,
        total_talents=22_800,
        total_attributes=3_500_000_000,
        level=500,
        tier=KnightTier.SUPREME_3
    )


def test_create_valid_snapshot(snapshot):
    assert snapshot.knight_power == 1_650_000_000
    assert snapshot.total_talents == 22_800
    assert snapshot.total_attributes == 3_500_000_000
    assert snapshot.level == 500
    assert snapshot.tier == KnightTier.SUPREME_3


def test_missing_optional_values():
    snapshot = KnightSnapshot(
        uuid4(),
        uuid4(),
        datetime.now(UTC)
    )

    assert snapshot.knight_power is None
    assert snapshot.total_talents is None
    assert snapshot.total_attributes is None
    assert snapshot.level is None
    assert snapshot.tier is None


@pytest.mark.parametrize(
    "field",
    ["snapshot_id", "player_knight_id"]
)
def test_invalid_ids(snapshot, field):
    with pytest.raises(ValueError):
        replace(snapshot, **{field: "invalid"})


@pytest.mark.parametrize(
    "field",
    [
        "knight_power",
        "total_talents",
        "total_attributes",
        "strength_talents",
        "intellect_talents",
        "leadership_talents",
        "charisma_talents",
        "strength_attributes",
        "intellect_attributes",
        "leadership_attributes",
        "charisma_attributes",
        "strength_book_bonus"
    ]
)
@pytest.mark.parametrize("value", [-1, 1.5, "100", True])
def test_invalid_numeric_values(snapshot, field, value):
    with pytest.raises(ValueError):
        replace(snapshot, **{field: value})


@pytest.mark.parametrize("level", [0, -1, 1.5, "500", True])
def test_invalid_level(snapshot, level):
    with pytest.raises(ValueError):
        replace(snapshot, level=level)


def test_invalid_tier(snapshot):
    with pytest.raises(ValueError):
        replace(snapshot, tier="Invalid")


def test_invalid_recording_date(snapshot):
    with pytest.raises(ValueError):
        replace(snapshot, recorded_at="2026-11-29")


def test_missing_timezone(snapshot):
    with pytest.raises(ValueError):
        replace(snapshot, recorded_at=datetime(2026, 11, 29))


def test_attributes_per_talent(snapshot):
    expected = 3_500_000_000 / 22_800

    assert snapshot.attributes_per_talent == pytest.approx(expected)


def test_attributes_per_talent_zero_talents(snapshot):
    updated = replace(snapshot, total_talents=0)

    assert updated.attributes_per_talent is None


def test_attributes_per_talent_missing_talents(snapshot):
    updated = replace(snapshot, total_talents=None)

    assert updated.attributes_per_talent is None


def test_attributes_per_talent_missing_attributes(snapshot):
    updated = replace(snapshot, total_attributes=None)

    assert updated.attributes_per_talent is None


def test_snapshot_is_immutable(snapshot):
    with pytest.raises(FrozenInstanceError):
        snapshot.knight_power = 2_000_000_000
