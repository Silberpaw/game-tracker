from dataclasses import replace
from uuid import UUID, uuid4

from app.domain.alliance import Alliance

from app.repositories.alliance_repository import AllianceRepository
from app.repositories.server_repository import ServerRepository


class AllianceService:

    def __init__(
        self,
        alliance_repository: AllianceRepository,
        server_repository: ServerRepository
    ):
        self.alliance_repository = alliance_repository
        self.server_repository = server_repository

    def create_alliance(
        self,
        server_id: UUID,
        name: str,
        tag: str
    ) -> Alliance:

        alliance = Alliance(
            alliance_id=uuid4(),
            server_id=server_id,
            name=name,
            tag=tag
        )

        if self.server_repository.get_by_id(server_id) is None:
            raise LookupError("Server not found")

        existing = self.alliance_repository.find_by_tag(
            server_id,
            tag
        )

        if existing is not None:
            raise ValueError("Alliance tag already exists on this server")

        self.alliance_repository.save(alliance)

        return alliance

    def get_alliance(self, alliance_id: UUID) -> Alliance:

        alliance = self.alliance_repository.get_by_id(
            alliance_id
        )

        if alliance is None:
            raise LookupError("Alliance not found")

        return alliance

    def get_all_alliances(self) -> list[Alliance]:

        return sorted(
            self.alliance_repository.get_all(),
            key=lambda alliance: alliance.name.casefold()
        )

    def get_alliances_by_server(
        self,
        server_id: UUID
    ) -> list[Alliance]:

        return sorted(
            self.alliance_repository.find_by_server(server_id),
            key=lambda alliance: alliance.name.casefold()
        )

    def find_alliance(
        self,
        server_id: UUID,
        tag: str
    ) -> Alliance | None:

        return self.alliance_repository.find_by_tag(
            server_id,
            tag.strip()
        )

    def rename_alliance(
        self,
        alliance_id: UUID,
        new_name: str
    ) -> Alliance:

        alliance = self.get_alliance(alliance_id)

        updated = replace(
            alliance,
            name=new_name
        )

        self.alliance_repository.save(updated)

        return updated

    def change_alliance_tag(
        self,
        alliance_id: UUID,
        new_tag: str
    ) -> Alliance:

        alliance = self.get_alliance(alliance_id)

        updated = replace(
            alliance,
            tag=new_tag
        )

        existing = self.alliance_repository.find_by_tag(
            alliance.server_id,
            new_tag
        )

        if (
            existing is not None
            and existing.alliance_id != alliance_id
        ):
            raise ValueError("Alliance tag already exists on this server")

        self.alliance_repository.save(updated)

        return updated

    def search_alliances(self, query: str) -> list[Alliance]:

        query = query.strip().casefold()

        if not query:
            return []

        return [
            alliance
            for alliance in self.get_all_alliances()
            if query in alliance.name.casefold()
            or query in alliance.tag.casefold()
        ]

    def get_alliance_count(self) -> int:

        return len(self.alliance_repository.get_all())