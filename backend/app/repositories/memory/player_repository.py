from uuid import UUID

from app.domain.player import Player
from app.repositories.player_repository import PlayerRepository


class InMemoryPlayerRepository(PlayerRepository):

    def __init__(self):
        self._players: dict[UUID, Player] = {}

    def save(self, player: Player) -> None:
        self._players[player.player_id] = player

    def get_by_id(self, player_id: UUID) -> Player | None:
        return self._players.get(player_id)

    def get_all(self) -> list[Player]:
        return list(self._players.values())

    def find_by_server(self, server_id: UUID) -> list[Player]:
        return [
            player
            for player in self._players.values()
            if player.server_id == server_id
        ]

    def find_by_alliance(self, alliance_id: UUID) -> list[Player]:
        return [
            player
            for player in self._players.values()
            if player.alliance_id == alliance_id
        ]

    def search_by_name(self, name: str) -> list[Player]:
        query = name.strip().casefold()

        if not query:
            return []

        return [
            player
            for player in self._players.values()
            if query in player.name.casefold()
        ]
