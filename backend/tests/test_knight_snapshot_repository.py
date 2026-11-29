from dataclasses import replace
from datetime import datetime, UTC, timedelta
from uuid import uuid4

import pytest

from app.domain.knight_snapshot import KnightSnapshot
from app.repositories.memory.knight_snapshot_repository import (
    InMemoryKnightSnapshotRepository
)


@pytest.fixture
def repository():
    return InMemoryKnightSnapshotRepository()


@pytest.fixture
def snapshots():
    player_knight_id = uuid4()
    start = datetime(2026, 11, 1, tzinfo=UTC)

    return [
        KnightSnapshot(
            snapshot_id=uuid4(),
            player_knight_id=player_knight_id,
            recorded_at=start + timedelta(days=day),
            total_talents=talents,
            knight_power=power
        )
        for day, talents, power in [
            (0, 18000, 1_000_000_000),
            (7, 20000, 1_200_000_000),
            (14, 22800, 1_650_000_000)
        ]
    ]


def test_save(repository, snapshots):
    snapshot = snapshots[0]

    repository.save(snapshot)

    assert repository.get_by_id(snapshot.snapshot_id) == snapshot


def test_unknown_snapshot(repository):
    assert repository.get_by_id(uuid4()) is None


def test_chronological_order(repository, snapshots):
    for snapshot in reversed(snapshots):
        repository.save(snapshot)

    assert repository.find_by_player_knight(
        snapshots[0].player_knight_id
    ) == snapshots


def test_latest(repository, snapshots):
    for snapshot in snapshots:
        repository.save(snapshot)

    assert repository.get_latest(
        snapshots[0].player_knight_id
    ) == snapshots[-1]


def test_earliest(repository, snapshots):
    for snapshot in snapshots:
        repository.save(snapshot)

    assert repository.get_earliest(
        snapshots[0].player_knight_id
    ) == snapshots[0]


def test_unknown_knight(repository):
    knight_id = uuid4()

    assert repository.find_by_player_knight(knight_id) == []
    assert repository.get_latest(knight_id) is None
    assert repository.get_earliest(knight_id) is None


def test_find_by_period(repository, snapshots):
    for snapshot in snapshots:
        repository.save(snapshot)

    result = repository.find_by_period(
        snapshots[0].player_knight_id,
        datetime(2026, 11, 7, tzinfo=UTC),
        datetime(2026, 11, 10, tzinfo=UTC)
    )

    assert result == [snapshots[1]]


def test_period_includes_boundaries(repository, snapshots):
    for snapshot in snapshots:
        repository.save(snapshot)

    result = repository.find_by_period(
        snapshots[0].player_knight_id,
        snapshots[0].recorded_at,
        snapshots[-1].recorded_at
    )

    assert result == snapshots


def test_invalid_period(repository):
    with pytest.raises(ValueError):
        repository.find_by_period(
            uuid4(),
            datetime(2026, 11, 20, tzinfo=UTC),
            datetime(2026, 11, 1, tzinfo=UTC)
        )


def test_period_without_timezone(repository):
    with pytest.raises(ValueError):
        repository.find_by_period(
            uuid4(),
            datetime(2026, 11, 1),
            datetime(2026, 11, 20)
        )


def test_cannot_overwrite_snapshot(repository, snapshots):
    snapshot = snapshots[0]

    repository.save(snapshot)

    updated = replace(snapshot, total_talents=999)

    with pytest.raises(ValueError):
        repository.save(updated)


def test_save_same_snapshot_again(repository, snapshots):
    snapshot = snapshots[0]

    repository.save(snapshot)
    repository.save(snapshot)

    assert repository.find_by_player_knight(
        snapshot.player_knight_id
    ) == [snapshot]


def test_other_knights_are_excluded(repository, snapshots):
    first = snapshots[0]
    second = replace(
        first,
        snapshot_id=uuid4(),
        player_knight_id=uuid4()
    )

    repository.save(first)
    repository.save(second)

    assert repository.find_by_player_knight(
        first.player_knight_id
    ) == [first]
