from uuid import UUID

from app.domain.knight import Knight
from app.repositories.knight_repository import KnightRepository


class InMemoryKnightRepository(KnightRepository):

    def __init__(self):
        self._knights: dict[UUID, Knight] = {}

    def save(self, knight: Knight) -> None:
        self._knights[knight.knight_id] = knight

    def get_by_id(self, knight_id: UUID) -> Knight | None:
        return self._knights.get(knight_id)

    def get_all(self) -> list[Knight]:
        return list(self._knights.values())

    def find_by_name(self, name: str) -> Knight | None:
        for knight in self._knights.values():
            if knight.name.casefold() == name.casefold():
                return knight

        return None

    def find_by_category(self, category: str) -> list[Knight]:
        return [
            knight
            for knight in self._knights.values()
            if knight.category is not None
            and knight.category.casefold() == category.casefold()
        ]
