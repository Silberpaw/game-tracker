from dataclasses import replace
from datetime import datetime, UTC, timedelta
from uuid import uuid4

import pytest

from app.domain.player_snapshot import PlayerSnapshot
from app.repositories.memory.player_snapshot_repository import (
    InMemoryPlayerSnapshotRepository
)


@pytest.fixture
def repository():
    return InMemoryPlayerSnapshotRepository()


@pytest.fixture
def snapshots():
    player_id = uuid4()
    server_id = uuid4()
    start = datetime(2026, 11, 1, tzinfo=UTC)

    return [
        PlayerSnapshot(
            snapshot_id=uuid4(),
            player_id=player_id,
            server_id=server_id,
            player_name="DragonKnight",
            state_power=power,
            recorded_at=start + timedelta(days=day)
        )
        for day, power in [
            (0, 10_000_000_000),
            (7, 11_000_000_000),
            (14, 12_000_000_000)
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

    assert repository.find_by_player(
        snapshots[0].player_id
    ) == snapshots


def test_latest(repository, snapshots):
    for snapshot in snapshots:
        repository.save(snapshot)

    assert repository.get_latest(
        snapshots[0].player_id
    ) == snapshots[-1]


def test_earliest(repository, snapshots):
    for snapshot in snapshots:
        repository.save(snapshot)

    assert repository.get_earliest(
        snapshots[0].player_id
    ) == snapshots[0]


def test_unknown_player(repository):
    player_id = uuid4()

    assert repository.find_by_player(player_id) == []
    assert repository.get_latest(player_id) is None
    assert repository.get_earliest(player_id) is None


def test_find_by_period(repository, snapshots):
    for snapshot in snapshots:
        repository.save(snapshot)

    result = repository.find_by_period(
        snapshots[0].player_id,
        datetime(2026, 11, 7, tzinfo=UTC),
        datetime(2026, 11, 10, tzinfo=UTC)
    )

    assert result == [snapshots[1]]


def test_period_includes_boundaries(repository, snapshots):
    for snapshot in snapshots:
        repository.save(snapshot)

    result = repository.find_by_period(
        snapshots[0].player_id,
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

    updated = replace(snapshot, state_power=999)

    with pytest.raises(ValueError):
        repository.save(updated)


def test_save_same_snapshot_again(repository, snapshots):
    snapshot = snapshots[0]

    repository.save(snapshot)
    repository.save(snapshot)

    assert repository.find_by_player(
        snapshot.player_id
    ) == [snapshot]


def test_other_players_are_excluded(repository, snapshots):
    first = snapshots[0]
    second = replace(
        first,
        snapshot_id=uuid4(),
        player_id=uuid4()
    )

    repository.save(first)
    repository.save(second)

    assert repository.find_by_player(first.player_id) == [first]
