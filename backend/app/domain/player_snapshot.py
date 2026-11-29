from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True, slots=True)
class PlayerSnapshot:
    snapshot_id: UUID
    player_id: UUID
    server_id: UUID
    player_name: str
    state_power: int
    recorded_at: datetime
    alliance_id: UUID | None = None
    vip_level: int | None = None
    rank: int | None = None

    def __post_init__(self):
        if not isinstance(self.snapshot_id, UUID):
            raise ValueError("Invalid snapshot ID")

        if not isinstance(self.player_id, UUID):
            raise ValueError("Invalid player ID")

        if not isinstance(self.server_id, UUID):
            raise ValueError("Invalid server ID")

        if not isinstance(self.player_name, str) or not self.player_name.strip():
            raise ValueError("Player name must not be empty")

        if type(self.state_power) is not int or self.state_power < 0:
            raise ValueError("State power must be a non-negative integer")

        if not isinstance(self.recorded_at, datetime):
            raise ValueError("Invalid recording date")

        if self.recorded_at.utcoffset() is None:
            raise ValueError("Recording date must include a timezone")

        if self.alliance_id is not None:
            if not isinstance(self.alliance_id, UUID):
                raise ValueError("Invalid alliance ID")

        if self.vip_level is not None:
            if type(self.vip_level) is not int or self.vip_level < 0:
                raise ValueError("Invalid VIP level")

        if self.rank is not None:
            if type(self.rank) is not int or self.rank <= 0:
                raise ValueError("Rank must be a positive integer")
