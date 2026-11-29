from uuid import UUID

from app.domain.player_knight import PlayerKnight
from app.repositories.player_knight_repository import (
    PlayerKnightRepository
)


class InMemoryPlayerKnightRepository(PlayerKnightRepository):

    def __init__(self):
        self._player_knights: dict[UUID, PlayerKnight] = {}

    def save(self, player_knight: PlayerKnight) -> None:
        existing = self.find_by_player_and_knight(
            player_knight.player_id,
            player_knight.knight_id
        )

        if (
            existing is not None
            and existing.player_knight_id != player_knight.player_knight_id
        ):
            raise ValueError("Player already owns this knight")

        self._player_knights[
            player_knight.player_knight_id
        ] = player_knight

    def get_by_id(
        self, player_knight_id: UUID
    ) -> PlayerKnight | None:

        return self._player_knights.get(player_knight_id)

    def get_all(self) -> list[PlayerKnight]:
        return list(self._player_knights.values())

    def find_by_player(self, player_id: UUID) -> list[PlayerKnight]:
        return [
            item
            for item in self._player_knights.values()
            if item.player_id == player_id
        ]

    def find_by_knight(self, knight_id: UUID) -> list[PlayerKnight]:
        return [
            item
            for item in self._player_knights.values()
            if item.knight_id == knight_id
        ]

    def find_by_player_and_knight(
        self, player_id: UUID, knight_id: UUID
    ) -> PlayerKnight | None:

        for item in self._player_knights.values():
            if (
                item.player_id == player_id
                and item.knight_id == knight_id
            ):
                return item

        return None
