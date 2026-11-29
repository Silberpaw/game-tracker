from uuid import UUID

from app.domain.server import Server
from app.repositories.server_repository import ServerRepository


class InMemoryServerRepository(ServerRepository):

    def __init__(self):
        self._servers: dict[UUID, Server] = {}

    def save(self, server: Server) -> None:
        self._servers[server.server_id] = server

    def get_by_id(self, server_id: UUID) -> Server | None:
        return self._servers.get(server_id)

    def get_all(self) -> list[Server]:
        return list(self._servers.values())

    def find_by_name(
        self, name: str, region: str
    ) -> Server | None:

        for server in self._servers.values():
            if (
                server.name.casefold() == name.casefold()
                and server.region.casefold() == region.casefold()
            ):
                return server

        return None
