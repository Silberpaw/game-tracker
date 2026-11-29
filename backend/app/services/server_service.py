from uuid import UUID, uuid4

from app.domain.server import Server
from app.repositories.server_repository import ServerRepository


class ServerService:

    def __init__(self, repository: ServerRepository):
        self.repository = repository

    def create_server(
        self,
        number: int,
        prefix: str,
        region: str
    ) -> Server:

        server = Server(
            server_id=uuid4(),
            number=number,
            prefix=prefix,
            region=region
        )

        existing = self.repository.find_by_name(
            server.name,
            server.region
        )

        if existing is not None:
            raise ValueError("Server already exists")

        self.repository.save(server)

        return server

    def get_server(self, server_id: UUID) -> Server:

        server = self.repository.get_by_id(server_id)

        if server is None:
            raise LookupError("Server not found")

        return server

    def get_all_servers(self) -> list[Server]:

        return sorted(
            self.repository.get_all(),
            key=lambda server: (
                server.region.casefold(),
                server.prefix.casefold(),
                server.number
            )
        )

    def find_server(
        self,
        name: str,
        region: str
    ) -> Server | None:

        return self.repository.find_by_name(
            name.strip(),
            region.strip()
        )

    def get_servers_by_region(
        self,
        region: str
    ) -> list[Server]:

        return [
            server
            for server in self.get_all_servers()
            if server.region.casefold() == region.strip().casefold()
        ]

    def get_server_count(self) -> int:

        return len(self.repository.get_all())