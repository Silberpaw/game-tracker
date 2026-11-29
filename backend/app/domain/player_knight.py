from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class PlayerKnight:
    player_knight_id: UUID
    player_id: UUID
    knight_id: UUID

    def __post_init__(self):
        if not isinstance(self.player_knight_id, UUID):
            raise ValueError("Invalid player knight ID")

        if not isinstance(self.player_id, UUID):
            raise ValueError("Invalid player ID")

        if not isinstance(self.knight_id, UUID):
            raise ValueError("Invalid knight ID")