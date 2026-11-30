from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class RankingEntry:
    rank: int
    entity_id: UUID
    value: int | float


def rank_values(values):
    ordered = sorted(values, key=lambda item: (-item[1], str(item[0])))
    result = []
    for index, (entity_id, value) in enumerate(ordered, 1):
        rank = result[-1].rank if result and result[-1].value == value else index
        result.append(RankingEntry(rank, entity_id, value))
    return result


class RankingService:
    def __init__(self, player_repository, player_snapshot_repository,
                 player_knight_repository, knight_snapshot_repository):
        self.players = player_repository
        self.player_snapshots = player_snapshot_repository
        self.ownership = player_knight_repository
        self.knight_snapshots = knight_snapshot_repository

    def player_ranking(self, server_id=None):
        players = self.players.get_all() if server_id is None else self.players.find_by_server(server_id)
        values = []
        for player in players:
            snapshot = self.player_snapshots.get_latest(player.player_id)
            if snapshot is not None:
                values.append((player.player_id, snapshot.state_power))
        return rank_values(values)

    def knight_ranking(self, metric="total_attributes", knight_id=None, server_id=None):
        if metric not in ("knight_power", "total_talents", "total_attributes", "attributes_per_talent"):
            raise ValueError("Unsupported metric")
        owned = self.ownership.get_all() if knight_id is None else self.ownership.find_by_knight(knight_id)
        values = []
        for entry in owned:
            if server_id is not None:
                player = self.players.get_by_id(entry.player_id)
                if player is None or player.server_id != server_id:
                    continue
            snapshot = self.knight_snapshots.get_latest(entry.player_knight_id)
            value = getattr(snapshot, metric) if snapshot is not None else None
            if value is not None:
                values.append((entry.player_knight_id, value))
        return rank_values(values)
