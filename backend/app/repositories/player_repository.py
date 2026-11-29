from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.player import Player


class PlayerRepository(ABC):

    @abstractmethod
    def save(self, player: Player) -> None:
        pass

    @abstractmethod
    def get_by_id(self, player_id: UUID) -> Player | None:
        pass

    @abstractmethod
    def get_all(self) -> list[Player]:
        pass

    @abstractmethod
    def find_by_server(self, server_id: UUID) -> list[Player]:
        pass

    @abstractmethod
    def find_by_alliance(self, alliance_id: UUID) -> list[Player]:
        pass

    @abstractmethod
    def search_by_name(self, name: str) -> list[Player]:
        pass
