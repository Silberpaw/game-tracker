from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.alliance import Alliance


class AllianceRepository(ABC):

    @abstractmethod
    def save(self, alliance: Alliance) -> None:
        pass

    @abstractmethod
    def get_by_id(self, alliance_id: UUID) -> Alliance | None:
        pass

    @abstractmethod
    def get_all(self) -> list[Alliance]:
        pass

    @abstractmethod
    def find_by_server(self, server_id: UUID) -> list[Alliance]:
        pass

    @abstractmethod
    def find_by_tag(
        self, server_id: UUID, tag: str
    ) -> Alliance | None:
        pass
from uuid import UUID

from app.domain.alliance import Alliance
from app.repositories.alliance_repository import AllianceRepository

