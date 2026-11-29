from dataclasses import dataclass, replace
from uuid import UUID


@dataclass(frozen=True, slots=True)
class Player:
    player_id: UUID
    server_id: UUID
    name: str
    alliance_id: UUID | None = None

    def __post_init__(self):
        if not isinstance(self.player_id, UUID):
            raise ValueError("Invalid player ID")

        if not isinstance(self.server_id, UUID):
            raise ValueError("Invalid server ID")

        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Player name must not be empty")

        if self.alliance_id is not None:
            if not isinstance(self.alliance_id, UUID):
                raise ValueError("Invalid alliance ID")

    def rename(self, new_name: str) -> "Player":
        return replace(self, name=new_name)

    def join_alliance(self, alliance_id: UUID) -> "Player":
        if not isinstance(alliance_id, UUID):
            raise ValueError("Invalid alliance ID")

        return replace(self, alliance_id=alliance_id)

    def leave_alliance(self) -> "Player":
        return replace(self, alliance_id=None)

    def transfer_server(self, server_id: UUID) -> "Player":
        return replace(
            self,
            server_id=server_id,
            alliance_id=None
        )
