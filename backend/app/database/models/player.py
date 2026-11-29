from uuid import UUID

from sqlalchemy import String, Uuid, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class PlayerModel(Base):

    __tablename__ = "players"

    player_id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True
    )

    server_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("servers.server_id"),
        nullable=False,
        index=True
    )

    alliance_id: Mapped[UUID | None] = mapped_column(
        Uuid,
        ForeignKey("alliances.alliance_id"),
        nullable=True,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        index=True
    )