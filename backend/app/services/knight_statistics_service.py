from uuid import UUID
from app.services.growth import calculate_growth, Growth


class KnightStatisticsService:
    METRICS = ('knight_power', 'total_talents', 'total_attributes')

    def __init__(self, snapshot_repository):
        self.snapshots = snapshot_repository

    def history(self, player_knight_id: UUID, start=None, end=None):
        if start is None and end is None:
            return self.snapshots.find_by_player_knight(player_knight_id)
        if start is None or end is None:
            raise ValueError("Both period boundaries are required")
        return self.snapshots.find_by_period(player_knight_id, start, end)

    def latest(self, player_knight_id: UUID):
        return self.snapshots.get_latest(player_knight_id)

    def growth(self, player_knight_id: UUID, metric='knight_power', start=None, end=None) -> Growth | None:
        if metric not in self.METRICS:
            raise ValueError("Unsupported metric")
        return calculate_growth(self.history(player_knight_id, start, end), metric)

    def attributes_per_talent(self, player_knight_id: UUID):
        snapshot = self.latest(player_knight_id)
        return snapshot.attributes_per_talent if snapshot is not None else None
