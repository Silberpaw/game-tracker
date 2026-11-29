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


class KnightSnapshotModel(Base):

    __tablename__ = "knight_snapshots"

    snapshot_id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True
    )

    player_knight_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("player_knights.player_knight_id"),
        nullable=False
    )

    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    knight_power: Mapped[int | None] = mapped_column(
        BigInteger
    )

    total_talents: Mapped[int | None] = mapped_column(
        Integer
    )

    total_attributes: Mapped[int | None] = mapped_column(
        BigInteger
    )

    level: Mapped[int | None] = mapped_column(
        Integer
    )

    tier: Mapped[str | None] = mapped_column(
        String(30)
    )

    strength_talents: Mapped[int | None] = mapped_column(
        Integer
    )

    intellect_talents: Mapped[int | None] = mapped_column(
        Integer
    )

    leadership_talents: Mapped[int | None] = mapped_column(
        Integer
    )

    charisma_talents: Mapped[int | None] = mapped_column(
        Integer
    )

    strength_attributes: Mapped[int | None] = mapped_column(
        BigInteger
    )

    intellect_attributes: Mapped[int | None] = mapped_column(
        BigInteger
    )

    leadership_attributes: Mapped[int | None] = mapped_column(
        BigInteger
    )

    charisma_attributes: Mapped[int | None] = mapped_column(
        BigInteger
    )

    strength_book_bonus: Mapped[int | None] = mapped_column(
        BigInteger
    )

    __table_args__ = (
        CheckConstraint(
            "level > 0",
            name="ck_knight_snapshot_level"
        ),
        *(
            CheckConstraint(
                f"{field} >= 0",
                name=f"ck_ks_{field}"
            )
            for field in (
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
        ),
        Index(
            "ix_knight_snapshot_history",
            "player_knight_id",
            "recorded_at"
        ),
    )