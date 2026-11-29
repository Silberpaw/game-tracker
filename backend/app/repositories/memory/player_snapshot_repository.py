from datetime import datetime
from uuid import UUID

from app.domain.player_snapshot import PlayerSnapshot
from app.repositories.player_snapshot_repository import (
    PlayerSnapshotRepository
)


class InMemoryPlayerSnapshotRepository(PlayerSnapshotRepository):

    def __init__(self):
        self._snapshots: dict[UUID, PlayerSnapshot] = {}

    def save(self, snapshot: PlayerSnapshot) -> None:
        existing = self._snapshots.get(snapshot.snapshot_id)

        if existing is not None and existing != snapshot:
            raise ValueError("Historical snapshot cannot be overwritten")

        self._snapshots[snapshot.snapshot_id] = snapshot

    def get_by_id(
        self, snapshot_id: UUID
    ) -> PlayerSnapshot | None:

        return self._snapshots.get(snapshot_id)

    def find_by_player(
        self, player_id: UUID
    ) -> list[PlayerSnapshot]:

        snapshots = [
            snapshot
            for snapshot in self._snapshots.values()
            if snapshot.player_id == player_id
        ]

        return sorted(
            snapshots,
            key=lambda snapshot: snapshot.recorded_at
        )

    def get_latest(
        self, player_id: UUID
    ) -> PlayerSnapshot | None:

        snapshots = self.find_by_player(player_id)

        return snapshots[-1] if snapshots else None

    def get_earliest(
        self, player_id: UUID
    ) -> PlayerSnapshot | None:

        snapshots = self.find_by_player(player_id)

        return snapshots[0] if snapshots else None

    def find_by_period(
        self,
        player_id: UUID,
        start: datetime,
        end: datetime
    ) -> list[PlayerSnapshot]:

        if start.utcoffset() is None or end.utcoffset() is None:
            raise ValueError("Dates must include a timezone")

        if start > end:
            raise ValueError("Start date must not be after end date")

        return [
            snapshot
            for snapshot in self.find_by_player(player_id)
            if start <= snapshot.recorded_at <= end
        ]
