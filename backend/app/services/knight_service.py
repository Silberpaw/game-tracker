from uuid import UUID, uuid4
from app.domain.knight import Knight
from app.domain.player_knight import PlayerKnight


class KnightService:
    def __init__(self, knight_repository, player_repository, player_knight_repository):
        self.knights = knight_repository
        self.players = player_repository
        self.ownership = player_knight_repository

    def create_knight(self, name: str, category=None, base_stars=None) -> Knight:
        knight = Knight(uuid4(), name, category, base_stars)
        if self.knights.find_by_name(name) is not None:
            raise ValueError("Knight already exists")
        self.knights.save(knight)
        return knight

    def get_knight(self, knight_id: UUID) -> Knight:
        knight = self.knights.get_by_id(knight_id)
        if knight is None:
            raise LookupError("Knight not found")
        return knight

    def get_all_knights(self):
        return sorted(self.knights.get_all(), key=lambda k: k.name.casefold())

    def assign_knight(self, player_id: UUID, knight_id: UUID) -> PlayerKnight:
        if self.players.get_by_id(player_id) is None:
            raise LookupError("Player not found")
        self.get_knight(knight_id)
        existing = self.ownership.find_by_player_and_knight(player_id, knight_id)
        if existing is not None:
            return existing
        owned = PlayerKnight(uuid4(), player_id, knight_id)
        self.ownership.save(owned)
        return owned

    def get_player_knights(self, player_id: UUID):
        return self.ownership.find_by_player(player_id)

    def get_knight_owners(self, knight_id: UUID):
        return self.ownership.find_by_knight(knight_id)
