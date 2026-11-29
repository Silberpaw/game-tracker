from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    String,
    Integer,
    BigInteger,
    Uuid,
    DateTime,
    ForeignKey,
    CheckConstraint,
    Index
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class PlayerSnapshotModel(Base):

    __tablename__ = "player_snapshots"

    snapshot_id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True
    )

    player_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("players.player_id"),
        nullable=False
    )

    server_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("servers.server_id"),
        nullable=False
    )

    alliance_id: Mapped[UUID | None] = mapped_column(
        Uuid,
        ForeignKey("alliances.alliance_id"),
        nullable=True
    )

    player_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    state_power: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False
    )

    vip_level: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    rank: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "state_power >= 0",
            name="ck_player_state_power"
        ),
        CheckConstraint(
            "vip_level >= 0",
            name="ck_player_vip_level"
        ),
        CheckConstraint(
            "rank > 0",
            name="ck_player_rank"
        ),
        Index(
            "ix_player_snapshot_history",
            "player_id",
            "recorded_at"
        ),
    )