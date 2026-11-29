from uuid import UUID, uuid4

from app.domain.player import Player

from app.repositories.player_repository import PlayerRepository
from app.repositories.server_repository import ServerRepository
from app.repositories.alliance_repository import AllianceRepository


class PlayerService:

    def __init__(
        self,
        player_repository: PlayerRepository,
        server_repository: ServerRepository,
        alliance_repository: AllianceRepository
    ):
        self.player_repository = player_repository
        self.server_repository = server_repository
        self.alliance_repository = alliance_repository

    def _validate_server(self, server_id: UUID) -> None:

        if self.server_repository.get_by_id(server_id) is None:
            raise LookupError("Server not found")

    def _validate_alliance(
        self,
        alliance_id: UUID,
        server_id: UUID
    ) -> None:

        alliance = self.alliance_repository.get_by_id(
            alliance_id
        )

        if alliance is None:
            raise LookupError("Alliance not found")

        if alliance.server_id != server_id:
            raise ValueError(
                "Alliance belongs to a different server"
            )

    def create_player(
        self,
        server_id: UUID,
        name: str,
        alliance_id: UUID | None = None
    ) -> Player:

        player = Player(
            player_id=uuid4(),
            server_id=server_id,
            name=name,
            alliance_id=alliance_id
        )

        self._validate_server(server_id)

        if alliance_id is not None:
            self._validate_alliance(
                alliance_id,
                server_id
            )

        self.player_repository.save(player)

        return player

    def get_player(self, player_id: UUID) -> Player:

        player = self.player_repository.get_by_id(
            player_id
        )

        if player is None:
            raise LookupError("Player not found")

        return player

    def get_all_players(self) -> list[Player]:

        return sorted(
            self.player_repository.get_all(),
            key=lambda player: player.name.casefold()
        )

    def get_players_by_server(
        self,
        server_id: UUID
    ) -> list[Player]:

        return sorted(
            self.player_repository.find_by_server(server_id),
            key=lambda player: player.name.casefold()
        )

    def get_players_by_alliance(
        self,
        alliance_id: UUID
    ) -> list[Player]:

        return sorted(
            self.player_repository.find_by_alliance(alliance_id),
            key=lambda player: player.name.casefold()
        )

    def search_players(self, query: str) -> list[Player]:

        return sorted(
            self.player_repository.search_by_name(query),
            key=lambda player: player.name.casefold()
        )

    def rename_player(
        self,
        player_id: UUID,
        new_name: str
    ) -> Player:

        player = self.get_player(player_id)

        updated = player.rename(new_name)

        self.player_repository.save(updated)

        return updated

    def join_alliance(
        self,
        player_id: UUID,
        alliance_id: UUID
    ) -> Player:

        player = self.get_player(player_id)

        self._validate_alliance(
            alliance_id,
            player.server_id
        )

        updated = player.join_alliance(alliance_id)

        self.player_repository.save(updated)

        return updated

    def leave_alliance(
        self,
        player_id: UUID
    ) -> Player:

        player = self.get_player(player_id)

        updated = player.leave_alliance()

        self.player_repository.save(updated)

        return updated

    def transfer_player(
        self,
        player_id: UUID,
        new_server_id: UUID
    ) -> Player:

        player = self.get_player(player_id)

        self._validate_server(new_server_id)

        if player.server_id == new_server_id:
            return player

        updated = player.transfer_server(new_server_id)

        self.player_repository.save(updated)

        return updated

    def get_player_count(self) -> int:

        return len(self.player_repository.get_all())

    def get_server_player_count(
        self,
        server_id: UUID
    ) -> int:

        return len(
            self.player_repository.find_by_server(server_id)
        )

    def get_alliance_player_count(
        self,
        alliance_id: UUID
    ) -> int:

        return len(
            self.player_repository.find_by_alliance(alliance_id)
        )