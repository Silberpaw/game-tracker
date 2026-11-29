from uuid import UUID

from sqlalchemy import (
    String,
    Integer,
    Uuid,
    UniqueConstraint,
    CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class ServerModel(Base):

    __tablename__ = "servers"

    server_id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True
    )

    number: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    prefix: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    region: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "number",
            "prefix",
            "region",
            name="uq_server_identity"
        ),
        CheckConstraint(
            "number > 0",
            name="ck_server_number_positive"
        ),
    )