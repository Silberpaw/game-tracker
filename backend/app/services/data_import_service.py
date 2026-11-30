from app.domain.player_snapshot import PlayerSnapshot
from app.domain.knight_snapshot import KnightSnapshot

class DataImportService:
    def __init__(self, players, ownership, player_snapshots, knight_snapshots):
        self.players = players
        self.ownership = ownership
        self.player_snapshots = player_snapshots
        self.knight_snapshots = knight_snapshots

    def record_player(self, observation):
        player = self.players.get_by_id(observation.player_id)
        if player is None:
            raise LookupError('Player not found')
        snapshot = PlayerSnapshot(**observation.model_dump(), server_id=player.server_id,
                                  player_name=player.name, alliance_id=player.alliance_id)
        self.player_snapshots.save(snapshot)
        return snapshot

    def record_knight(self, observation):
        if self.ownership.get_by_id(observation.player_knight_id) is None:
            raise LookupError('Knight ownership not found')
        snapshot = KnightSnapshot(**observation.model_dump())
        self.knight_snapshots.save(snapshot)
        return snapshot
