from datetime import datetime
from uuid import UUID

from app.domain.knight_snapshot import KnightSnapshot
from app.repositories.knight_snapshot_repository import (
    KnightSnapshotRepository
)


class InMemoryKnightSnapshotRepository(KnightSnapshotRepository):

    def __init__(self):
        self._snapshots: dict[UUID, KnightSnapshot] = {}

    def save(self, snapshot: KnightSnapshot) -> None:
        existing = self._snapshots.get(snapshot.snapshot_id)

        if existing is not None and existing != snapshot:
            raise ValueError("Historical snapshot cannot be overwritten")

        self._snapshots[snapshot.snapshot_id] = snapshot

    def get_by_id(
        self, snapshot_id: UUID
    ) -> KnightSnapshot | None:

        return self._snapshots.get(snapshot_id)

    def find_by_player_knight(
        self, player_knight_id: UUID
    ) -> list[KnightSnapshot]:

        snapshots = [
            snapshot
            for snapshot in self._snapshots.values()
            if snapshot.player_knight_id == player_knight_id
        ]

        return sorted(
            snapshots,
            key=lambda snapshot: snapshot.recorded_at
        )

    def get_latest(
        self, player_knight_id: UUID
    ) -> KnightSnapshot | None:

        snapshots = self.find_by_player_knight(player_knight_id)

        return snapshots[-1] if snapshots else None

    def get_earliest(
        self, player_knight_id: UUID
    ) -> KnightSnapshot | None:

        snapshots = self.find_by_player_knight(player_knight_id)

        return snapshots[0] if snapshots else None

    def find_by_period(
        self,
        player_knight_id: UUID,
        start: datetime,
        end: datetime
    ) -> list[KnightSnapshot]:

        if start.utcoffset() is None or end.utcoffset() is None:
            raise ValueError("Dates must include a timezone")

        if start > end:
            raise ValueError("Start date must not be after end date")

        return [
            snapshot
            for snapshot in self.find_by_player_knight(player_knight_id)
            if start <= snapshot.recorded_at <= end
        ]
