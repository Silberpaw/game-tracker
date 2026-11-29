from datetime import datetime, timedelta, timezone
from dataclasses import replace
from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError

from app.domain.knight_snapshot import KnightSnapshot
from app.domain.knight_tier import KnightTier
from app.repositories.postgres import (
    PostgresKnightSnapshotRepository
)


@pytest.fixture
def repository(db_session):
    return PostgresKnightSnapshotRepository(db_session)


@pytest.fixture
def snapshot(saved_player_knight):
    return KnightSnapshot(
        snapshot_id=uuid4(),
        player_knight_id=saved_player_knight.player_knight_id,
        recorded_at=datetime.now(timezone.utc),
        knight_power=1_500_000_000,
        total_talents=24_000,
        total_attributes=8_000_000_000,
        level=500,
        tier=KnightTier.SUPREME_3,
        strength_talents=10_000,
        intellect_talents=6_000,
        leadership_talents=4_000,
        charisma_talents=4_000,
        strength_attributes=3_000_000_000,
        intellect_attributes=2_000_000_000,
        leadership_attributes=1_500_000_000,
        charisma_attributes=1_500_000_000,
        strength_book_bonus=500_000_000
    )


@pytest.fixture
def saved_snapshot(repository, snapshot):
    repository.save(snapshot)
    return snapshot


def test_save_and_get(repository, saved_snapshot):
    assert repository.get_by_id(
        saved_snapshot.snapshot_id
    ) == saved_snapshot


def test_get_unknown_snapshot(repository):
    assert repository.get_by_id(uuid4()) is None


def test_find_by_player_knight(repository, saved_snapshot):
    assert saved_snapshot in repository.find_by_player_knight(
        saved_snapshot.player_knight_id
    )


def test_find_unknown_player_knight(repository):
    assert repository.find_by_player_knight(uuid4()) == []


def test_chronological_order(repository, snapshot):
    newer = replace(
        snapshot,
        snapshot_id=uuid4(),
        recorded_at=snapshot.recorded_at + timedelta(days=7)
    )

    repository.save(newer)
    repository.save(snapshot)

    assert repository.find_by_player_knight(
        snapshot.player_knight_id
    ) == [snapshot, newer]


def test_get_latest(repository, saved_snapshot):
    newer = replace(
        saved_snapshot,
        snapshot_id=uuid4(),
        knight_power=1_800_000_000,
        recorded_at=saved_snapshot.recorded_at + timedelta(days=7)
    )

    repository.save(newer)

    assert repository.get_latest(
        saved_snapshot.player_knight_id
    ) == newer


def test_get_earliest(repository, saved_snapshot):
    older = replace(
        saved_snapshot,
        snapshot_id=uuid4(),
        knight_power=1_200_000_000,
        recorded_at=saved_snapshot.recorded_at - timedelta(days=7)
    )

    repository.save(older)

    assert repository.get_earliest(
        saved_snapshot.player_knight_id
    ) == older


def test_latest_without_snapshots(repository):
    assert repository.get_latest(uuid4()) is None


def test_earliest_without_snapshots(repository):
    assert repository.get_earliest(uuid4()) is None


def test_find_by_period(repository, saved_snapshot):
    start = saved_snapshot.recorded_at - timedelta(days=1)
    end = saved_snapshot.recorded_at + timedelta(days=1)

    assert repository.find_by_period(
        saved_snapshot.player_knight_id,
        start,
        end
    ) == [saved_snapshot]


def test_period_includes_boundaries(repository, saved_snapshot):
    assert repository.find_by_period(
        saved_snapshot.player_knight_id,
        saved_snapshot.recorded_at,
        saved_snapshot.recorded_at
    ) == [saved_snapshot]


def test_snapshot_outside_period(repository, saved_snapshot):
    start = saved_snapshot.recorded_at + timedelta(days=1)
    end = saved_snapshot.recorded_at + timedelta(days=7)

    assert repository.find_by_period(
        saved_snapshot.player_knight_id,
        start,
        end
    ) == []


def test_invalid_period(repository, snapshot):
    with pytest.raises(ValueError):
        repository.find_by_period(
            snapshot.player_knight_id,
            snapshot.recorded_at,
            snapshot.recorded_at - timedelta(days=1)
        )


def test_period_without_timezone(repository, snapshot):
    with pytest.raises(ValueError):
        repository.find_by_period(
            snapshot.player_knight_id,
            datetime(2026, 1, 1),
            datetime(2026, 2, 1)
        )


def test_snapshot_cannot_be_modified(repository, saved_snapshot):
    modified = replace(
        saved_snapshot,
        knight_power=9_000_000_000
    )

    with pytest.raises(ValueError):
        repository.save(modified)


def test_save_same_snapshot(repository, saved_snapshot):
    repository.save(saved_snapshot)

    assert len(repository.find_by_player_knight(
        saved_snapshot.player_knight_id
    )) == 1


def test_tier_conversion(repository, saved_snapshot):
    result = repository.get_by_id(
        saved_snapshot.snapshot_id
    )

    assert isinstance(result.tier, KnightTier)
    assert result.tier == KnightTier.SUPREME_3


def test_missing_optional_fields(repository, snapshot):
    minimal = KnightSnapshot(
        snapshot_id=uuid4(),
        player_knight_id=snapshot.player_knight_id,
        recorded_at=snapshot.recorded_at
    )

    repository.save(minimal)

    assert repository.get_by_id(
        minimal.snapshot_id
    ) == minimal


def test_attributes_per_talent(repository, saved_snapshot):
    result = repository.get_by_id(
        saved_snapshot.snapshot_id
    )

    assert result.attributes_per_talent == pytest.approx(
        8_000_000_000 / 24_000
    )


def test_large_values(repository, snapshot):
    large = replace(
        snapshot,
        knight_power=5_000_000_000,
        total_attributes=30_000_000_000
    )

    repository.save(large)

    assert repository.get_by_id(
        large.snapshot_id
    ) == large


def test_invalid_player_knight(repository, snapshot):
    invalid = replace(
        snapshot,
        player_knight_id=uuid4()
    )

    with pytest.raises(IntegrityError):
        repository.save(invalid)