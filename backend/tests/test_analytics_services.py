from datetime import datetime, timedelta, timezone
from uuid import uuid4
from dataclasses import replace
import pytest
from app.domain.player import Player
from app.domain.player_snapshot import PlayerSnapshot
from app.domain.knight_snapshot import KnightSnapshot
from app.repositories.memory.player_repository import InMemoryPlayerRepository
from app.repositories.memory.knight_repository import InMemoryKnightRepository
from app.repositories.memory.player_knight_repository import InMemoryPlayerKnightRepository
from app.repositories.memory.player_snapshot_repository import InMemoryPlayerSnapshotRepository
from app.repositories.memory.knight_snapshot_repository import InMemoryKnightSnapshotRepository
from app.services.knight_service import KnightService
from app.services.player_statistics_service import PlayerStatisticsService
from app.services.knight_statistics_service import KnightStatisticsService
from app.services.ranking_service import RankingService, rank_values
from app.services.comparison_service import ComparisonService


@pytest.fixture
def data():
    players = InMemoryPlayerRepository()
    knights = InMemoryKnightRepository()
    ownership = InMemoryPlayerKnightRepository()
    ps = InMemoryPlayerSnapshotRepository()
    ks = InMemoryKnightSnapshotRepository()
    player = Player(player_id=uuid4(), server_id=uuid4(), name="Demo")
    players.save(player)
    service = KnightService(knights, players, ownership)
    knight = service.create_knight("Shakespeare")
    owned = service.assign_knight(player.player_id, knight.knight_id)
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    first = PlayerSnapshot(snapshot_id=uuid4(), player_id=player.player_id,
                           server_id=player.server_id, player_name=player.name,
                           state_power=1000, recorded_at=now)
    ps.save(first)
    ps.save(replace(first, snapshot_id=uuid4(), state_power=1500, recorded_at=now+timedelta(days=5)))
    kfirst = KnightSnapshot(snapshot_id=uuid4(), player_knight_id=owned.player_knight_id,
                            recorded_at=now, total_attributes=1000, total_talents=10)
    ks.save(kfirst)
    ks.save(replace(kfirst, snapshot_id=uuid4(), total_attributes=2000, recorded_at=now+timedelta(days=5)))
    return players, ownership, ps, ks, player, knight, owned, service


def test_assign_idempotent(data):
    *_, player, knight, owned, service = data
    assert service.assign_knight(player.player_id, knight.knight_id) == owned


def test_duplicate_knight(data):
    with pytest.raises(ValueError):
        data[-1].create_knight("shakespeare")


def test_unknown_player(data):
    with pytest.raises(LookupError):
        data[-1].assign_knight(uuid4(), data[5].knight_id)


def test_owners(data):
    assert data[-1].get_knight_owners(data[5].knight_id) == [data[6]]


def test_player_growth(data):
    growth = PlayerStatisticsService(data[2]).growth(data[4].player_id)
    assert (growth.absolute, growth.percent, growth.per_day) == (500, 50, 100)


def test_unknown_growth(data):
    assert PlayerStatisticsService(data[2]).growth(uuid4()) is None


def test_knight_growth(data):
    service = KnightStatisticsService(data[3])
    assert service.growth(data[6].player_knight_id, "total_attributes").percent == 100
    assert service.attributes_per_talent(data[6].player_knight_id) == 200


def test_missing_metric(data):
    assert KnightStatisticsService(data[3]).growth(data[6].player_knight_id) is None


def test_invalid_metric(data):
    with pytest.raises(ValueError):
        KnightStatisticsService(data[3]).growth(data[6].player_knight_id, "unknown")


def test_rank_ties():
    result = rank_values([(uuid4(), 100), (uuid4(), 200), (uuid4(), 200)])
    assert [r.rank for r in result] == [1, 1, 3]


def test_player_ranking(data):
    service = RankingService(data[0], data[2], data[1], data[3])
    assert service.player_ranking()[0].value == 1500
    assert service.player_ranking(uuid4()) == []


def test_knight_ranking(data):
    service = RankingService(data[0], data[2], data[1], data[3])
    assert service.knight_ranking("attributes_per_talent")[0].value == 200
    assert service.knight_ranking()[0].value == 2000
    assert service.knight_ranking("knight_power") == []


def test_compare_players(data):
    service = ComparisonService(data[2], data[3])
    result = service.compare_players([data[4].player_id, uuid4()])
    assert [r.value for r in result] == [1500, None]


def test_compare_knights(data):
    service = ComparisonService(data[2], data[3])
    assert service.compare_knights([data[6].player_knight_id])[0].value == 200
