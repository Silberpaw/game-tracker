from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.knight import Knight


class KnightRepository(ABC):

    @abstractmethod
    def save(self, knight: Knight) -> None:
        pass

    @abstractmethod
    def get_by_id(self, knight_id: UUID) -> Knight | None:
        pass

    @abstractmethod
    def get_all(self) -> list[Knight]:
        pass

    @abstractmethod
    def find_by_name(self, name: str) -> Knight | None:
        pass

    @abstractmethod
    def find_by_category(self, category: str) -> list[Knight]:
        pass
