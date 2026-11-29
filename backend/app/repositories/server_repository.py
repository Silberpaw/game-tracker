from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.server import Server


class ServerRepository(ABC):

    @abstractmethod
    def save(self, server: Server) -> None:
        pass

    @abstractmethod
    def get_by_id(self, server_id: UUID) -> Server | None:
        pass

    @abstractmethod
    def get_all(self) -> list[Server]:
        pass

    @abstractmethod
    def find_by_name(
        self, name: str, region: str
    ) -> Server | None:
        pass
