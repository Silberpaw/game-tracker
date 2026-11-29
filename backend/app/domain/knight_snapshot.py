from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from .knight_tier import KnightTier


@dataclass(frozen=True, slots=True)
class KnightSnapshot:
    snapshot_id: UUID
    player_knight_id: UUID
    recorded_at: datetime

    knight_power: int | None = None
    total_talents: int | None = None
    total_attributes: int | None = None

    level: int | None = None
    tier: KnightTier | None = None

    strength_talents: int | None = None
    intellect_talents: int | None = None
    leadership_talents: int | None = None
    charisma_talents: int | None = None

    strength_attributes: int | None = None
    intellect_attributes: int | None = None
    leadership_attributes: int | None = None
    charisma_attributes: int | None = None

    strength_book_bonus: int | None = None

    def __post_init__(self):
        if not isinstance(self.snapshot_id, UUID):
            raise ValueError("Invalid snapshot ID")

        if not isinstance(self.player_knight_id, UUID):
            raise ValueError("Invalid player knight ID")

        if not isinstance(self.recorded_at, datetime):
            raise ValueError("Invalid recording date")

        if self.recorded_at.utcoffset() is None:
            raise ValueError("Recording date must include a timezone")

        numeric_fields = (
            "knight_power",
            "total_talents",
            "total_attributes",
            "strength_talents",
            "intellect_talents",
            "leadership_talents",
            "charisma_talents",
            "strength_attributes",
            "intellect_attributes",
            "leadership_attributes",
            "charisma_attributes",
            "strength_book_bonus"
        )

        for field in numeric_fields:
            value = getattr(self, field)

            if value is not None:
                if type(value) is not int or value < 0:
                    raise ValueError(
                        f"{field} must be a non-negative integer"
                    )

        if self.level is not None:
            if type(self.level) is not int or self.level <= 0:
                raise ValueError("Invalid knight level")

        if self.tier is not None:
            if not isinstance(self.tier, KnightTier):
                raise ValueError("Invalid knight tier")

    @property
    def attributes_per_talent(self) -> float | None:
        if self.total_attributes is None:
            return None

        if self.total_talents is None or self.total_talents == 0:
            return None

        return self.total_attributes / self.total_talents
