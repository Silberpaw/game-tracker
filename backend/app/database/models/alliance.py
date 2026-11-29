from uuid import UUID

from sqlalchemy import (
    String,
    Uuid,
    ForeignKey,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class AllianceModel(Base):

    __tablename__ = "alliances"

    alliance_id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True
    )

    server_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("servers.server_id"),
        nullable=False,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    tag: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "server_id",
            "tag",
            name="uq_alliance_server_tag"
        ),
    )