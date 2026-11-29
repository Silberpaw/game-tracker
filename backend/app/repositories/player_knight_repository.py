from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.player_knight import PlayerKnight


class PlayerKnightRepository(ABC):

    @abstractmethod
    def save(self, player_knight: PlayerKnight) -> None:
        pass

    @abstractmethod
    def get_by_id(
        self, player_knight_id: UUID
    ) -> PlayerKnight | None:
        pass

    @abstractmethod
    def get_all(self) -> list[PlayerKnight]:
        pass

    @abstractmethod
    def find_by_player(self, player_id: UUID) -> list[PlayerKnight]:
        pass

    @abstractmethod
    def find_by_knight(self, knight_id: UUID) -> list[PlayerKnight]:
        pass

    @abstractmethod
    def find_by_player_and_knight(
        self, player_id: UUID, knight_id: UUID
    ) -> PlayerKnight | None:
        pass
