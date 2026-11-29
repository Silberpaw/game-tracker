from uuid import UUID

from sqlalchemy import (
    String,
    Integer,
    Uuid,
    CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class KnightModel(Base):

    __tablename__ = "knights"

    knight_id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        unique=True
    )

    category: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        index=True
    )

    base_stars: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    __table_args__ = (
        CheckConstraint(
            "base_stars > 0",
            name="ck_knight_base_stars"
        ),
    )