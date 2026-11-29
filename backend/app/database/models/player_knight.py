from uuid import UUID

from sqlalchemy import (
    Uuid,
    ForeignKey,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class PlayerKnightModel(Base):

    __tablename__ = "player_knights"

    player_knight_id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True
    )

    player_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("players.player_id"),
        nullable=False,
        index=True
    )

    knight_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("knights.knight_id"),
        nullable=False,
        index=True
    )

    __table_args__ = (
        UniqueConstraint(
            "player_id",
            "knight_id",
            name="uq_player_knight"
        ),
    )