from uuid import UUID

from app.domain.alliance import Alliance
from app.repositories.alliance_repository import AllianceRepository


class InMemoryAllianceRepository(AllianceRepository):

    def __init__(self):
        self._alliances: dict[UUID, Alliance] = {}

    def save(self, alliance: Alliance) -> None:
        self._alliances[alliance.alliance_id] = alliance

    def get_by_id(self, alliance_id: UUID) -> Alliance | None:
        return self._alliances.get(alliance_id)

    def get_all(self) -> list[Alliance]:
        return list(self._alliances.values())

    def find_by_server(self, server_id: UUID) -> list[Alliance]:
        return [
            alliance
            for alliance in self._alliances.values()
            if alliance.server_id == server_id
        ]

    def find_by_tag(
        self, server_id: UUID, tag: str
    ) -> Alliance | None:

        for alliance in self._alliances.values():
            if (
                alliance.server_id == server_id
                and alliance.tag.casefold() == tag.casefold()
            ):
                return alliance

        return None