from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True, slots=True)
class ComparisonEntry:
    entity_id: UUID
    value: int | float | None
    recorded_at: datetime | None


class ComparisonService:
    def __init__(self, player_snapshot_repository, knight_snapshot_repository):
        self.players = player_snapshot_repository
        self.knights = knight_snapshot_repository

    @staticmethod
    def _compare(repository, ids, metric):
        result = []
        for entity_id in dict.fromkeys(ids):
            snapshot = repository.get_latest(entity_id)
            result.append(ComparisonEntry(entity_id, getattr(snapshot, metric) if snapshot else None,
                                          snapshot.recorded_at if snapshot else None))
        return result

    def compare_players(self, player_ids):
        return self._compare(self.players, player_ids, "state_power")

    def compare_knights(self, player_knight_ids, metric="attributes_per_talent"):
        if metric not in ("knight_power", "total_talents", "total_attributes", "attributes_per_talent"):
            raise ValueError("Unsupported metric")
        return self._compare(self.knights, player_knight_ids, metric)
