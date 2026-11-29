from datetime import datetime, timedelta, timezone
from dataclasses import replace
from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError

from app.domain.player_snapshot import PlayerSnapshot
from app.repositories.postgres import (
    PostgresPlayerSnapshotRepository
)


@pytest.fixture
def repository(db_session):
    return PostgresPlayerSnapshotRepository(db_session)


@pytest.fixture
def snapshot(saved_player):
    return PlayerSnapshot(
        snapshot_id=uuid4(),
        player_id=saved_player.player_id,
        server_id=saved_player.server_id,
        player_name=saved_player.name,
        alliance_id=saved_player.alliance_id,
        state_power=12_000_000_000,
        vip_level=10,
        rank=15,
        recorded_at=datetime.now(timezone.utc)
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


def test_find_by_player(repository, saved_snapshot):
    assert saved_snapshot in repository.find_by_player(
        saved_snapshot.player_id
    )


def test_find_unknown_player(repository):
    assert repository.find_by_player(uuid4()) == []


def test_chronological_order(repository, snapshot):
    newer = replace(
        snapshot,
        snapshot_id=uuid4(),
        recorded_at=snapshot.recorded_at + timedelta(days=7)
    )

    repository.save(newer)
    repository.save(snapshot)

    assert repository.find_by_player(
        snapshot.player_id
    ) == [snapshot, newer]


def test_get_latest(repository, saved_snapshot):
    newer = replace(
        saved_snapshot,
        snapshot_id=uuid4(),
        state_power=15_000_000_000,
        recorded_at=saved_snapshot.recorded_at + timedelta(days=7)
    )

    repository.save(newer)

    assert repository.get_latest(
        saved_snapshot.player_id
    ) == newer


def test_get_earliest(repository, saved_snapshot):
    older = replace(
        saved_snapshot,
        snapshot_id=uuid4(),
        state_power=10_000_000_000,
        recorded_at=saved_snapshot.recorded_at - timedelta(days=7)
    )

    repository.save(older)

    assert repository.get_earliest(
        saved_snapshot.player_id
    ) == older


def test_latest_without_snapshots(repository):
    assert repository.get_latest(uuid4()) is None


def test_earliest_without_snapshots(repository):
    assert repository.get_earliest(uuid4()) is None


def test_find_by_period(repository, saved_snapshot):
    start = saved_snapshot.recorded_at - timedelta(days=1)
    end = saved_snapshot.recorded_at + timedelta(days=1)

    assert repository.find_by_period(
        saved_snapshot.player_id,
        start,
        end
    ) == [saved_snapshot]


def test_period_includes_boundaries(repository, saved_snapshot):
    assert repository.find_by_period(
        saved_snapshot.player_id,
        saved_snapshot.recorded_at,
        saved_snapshot.recorded_at
    ) == [saved_snapshot]


def test_snapshot_outside_period(repository, saved_snapshot):
    start = saved_snapshot.recorded_at + timedelta(days=1)
    end = saved_snapshot.recorded_at + timedelta(days=7)

    assert repository.find_by_period(
        saved_snapshot.player_id,
        start,
        end
    ) == []


def test_invalid_period(repository, snapshot):
    with pytest.raises(ValueError):
        repository.find_by_period(
            snapshot.player_id,
            snapshot.recorded_at,
            snapshot.recorded_at - timedelta(days=1)
        )


def test_period_without_timezone(repository, snapshot):
    with pytest.raises(ValueError):
        repository.find_by_period(
            snapshot.player_id,
            datetime(2026, 1, 1),
            datetime(2026, 2, 1)
        )


def test_snapshot_cannot_be_modified(repository, saved_snapshot):
    modified = replace(
        saved_snapshot,
        state_power=99_000_000_000
    )

    with pytest.raises(ValueError):
        repository.save(modified)


def test_save_same_snapshot(repository, saved_snapshot):
    repository.save(saved_snapshot)

    assert len(repository.find_by_player(
        saved_snapshot.player_id
    )) == 1


def test_optional_fields(repository, snapshot):
    modified = replace(
        snapshot,
        alliance_id=None,
        vip_level=None,
        rank=None
    )

    repository.save(modified)

    assert repository.get_by_id(
        modified.snapshot_id
    ) == modified


def test_invalid_player(repository, snapshot):
    invalid = replace(
        snapshot,
        player_id=uuid4()
    )

    with pytest.raises(IntegrityError):
        repository.save(invalid)


def test_invalid_server(repository, snapshot):
    invalid = replace(
        snapshot,
        server_id=uuid4()
    )

    with pytest.raises(IntegrityError):
        repository.save(invalid)