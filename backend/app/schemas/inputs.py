from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field, AwareDatetime
from app.domain.knight_tier import KnightTier

class PlayerObservation(BaseModel):
    snapshot_id: UUID
    player_id: UUID
    recorded_at: AwareDatetime
    state_power: int = Field(ge=0, le=9223372036854775807, strict=True)
    vip_level: int | None = Field(default=None, ge=0, strict=True)
    rank: int | None = Field(default=None, gt=0, strict=True)

class KnightObservation(BaseModel):
    snapshot_id: UUID
    player_knight_id: UUID
    recorded_at: AwareDatetime
    knight_power: int | None = Field(default=None, ge=0, strict=True)
    total_talents: int | None = Field(default=None, ge=0, strict=True)
    total_attributes: int | None = Field(default=None, ge=0, strict=True)
    level: int | None = Field(default=None, gt=0, strict=True)
    tier: KnightTier | None = None
    strength_attributes: int | None = Field(default=None, ge=0, le=9223372036854775807, strict=True)
    intellect_attributes: int | None = Field(default=None, ge=0, le=9223372036854775807, strict=True)
    leadership_attributes: int | None = Field(default=None, ge=0, le=9223372036854775807, strict=True)
    charisma_attributes: int | None = Field(default=None, ge=0, le=9223372036854775807, strict=True)


class CalculatorInput(BaseModel):
    strength_talents: int = Field(default=0, ge=0, le=10**12)
    talent_stars: int = Field(default=0, ge=0, le=10**12)
    level: int = Field(default=1, ge=1, le=10**6)
    book_bonus: int = Field(default=0, ge=0, le=10**18)
    charm: int = Field(default=0, ge=0, le=10**12)
