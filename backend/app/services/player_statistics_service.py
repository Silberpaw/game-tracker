from uuid import UUID
from app.services.growth import calculate_growth, Growth


class PlayerStatisticsService:
    METRICS = ('state_power',)

    def __init__(self, snapshot_repository):
        self.snapshots = snapshot_repository

    def history(self, player_id: UUID, start=None, end=None):
        if start is None and end is None:
            return self.snapshots.find_by_player(player_id)
        if start is None or end is None:
            raise ValueError("Both period boundaries are required")
        return self.snapshots.find_by_period(player_id, start, end)

    def latest(self, player_id: UUID):
        return self.snapshots.get_latest(player_id)

    def growth(self, player_id: UUID, metric='state_power', start=None, end=None) -> Growth | None:
        if metric not in self.METRICS:
            raise ValueError("Unsupported metric")
        return calculate_growth(self.history(player_id, start, end), metric)
