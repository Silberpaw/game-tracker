from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.knight_snapshot import KnightSnapshot
from app.domain.knight_tier import KnightTier
from app.database.models.knight_snapshot import KnightSnapshotModel
from app.repositories.knight_snapshot_repository import (
    KnightSnapshotRepository
)


class PostgresKnightSnapshotRepository(KnightSnapshotRepository):

    def __init__(self, session: Session):
        self.session = session

    @staticmethod
    def _to_domain(model: KnightSnapshotModel) -> KnightSnapshot:

        return KnightSnapshot(
            snapshot_id=model.snapshot_id,
            player_knight_id=model.player_knight_id,
            recorded_at=model.recorded_at,
            knight_power=model.knight_power,
            total_talents=model.total_talents,
            total_attributes=model.total_attributes,
            level=model.level,
            tier=(
                KnightTier(model.tier)
                if model.tier is not None
                else None
            ),
            strength_talents=model.strength_talents,
            intellect_talents=model.intellect_talents,
            leadership_talents=model.leadership_talents,
            charisma_talents=model.charisma_talents,
            strength_attributes=model.strength_attributes,
            intellect_attributes=model.intellect_attributes,
            leadership_attributes=model.leadership_attributes,
            charisma_attributes=model.charisma_attributes,
            strength_book_bonus=model.strength_book_bonus
        )

    def save(self, snapshot: KnightSnapshot) -> None:

        existing = self.get_by_id(snapshot.snapshot_id)

        if existing is not None:
            if existing != snapshot:
                raise ValueError(
                    "Existing snapshots cannot be modified"
                )
            return

        model = KnightSnapshotModel(
            snapshot_id=snapshot.snapshot_id,
            player_knight_id=snapshot.player_knight_id,
            recorded_at=snapshot.recorded_at,
            knight_power=snapshot.knight_power,
            total_talents=snapshot.total_talents,
            total_attributes=snapshot.total_attributes,
            level=snapshot.level,
            tier=(
                snapshot.tier.value
                if snapshot.tier is not None
                else None
            ),
            strength_talents=snapshot.strength_talents,
            intellect_talents=snapshot.intellect_talents,
            leadership_talents=snapshot.leadership_talents,
            charisma_talents=snapshot.charisma_talents,
            strength_attributes=snapshot.strength_attributes,
            intellect_attributes=snapshot.intellect_attributes,
            leadership_attributes=snapshot.leadership_attributes,
            charisma_attributes=snapshot.charisma_attributes,
            strength_book_bonus=snapshot.strength_book_bonus
        )

        self.session.add(model)
        self.session.flush()

    def get_by_id(
        self,
        snapshot_id: UUID
    ) -> KnightSnapshot | None:

        model = self.session.get(
            KnightSnapshotModel,
            snapshot_id
        )

        if model is None:
            return None

        return self._to_domain(model)

    def find_by_player_knight(
        self,
        player_knight_id: UUID
    ) -> list[KnightSnapshot]:

        statement = (
            select(KnightSnapshotModel)
            .where(
                KnightSnapshotModel.player_knight_id
                == player_knight_id
            )
            .order_by(
                KnightSnapshotModel.recorded_at.asc(),
                KnightSnapshotModel.snapshot_id.asc()
            )
        )

        models = self.session.scalars(statement).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def get_latest(
        self,
        player_knight_id: UUID
    ) -> KnightSnapshot | None:

        statement = (
            select(KnightSnapshotModel)
            .where(
                KnightSnapshotModel.player_knight_id
                == player_knight_id
            )
            .order_by(
                KnightSnapshotModel.recorded_at.desc(),
                KnightSnapshotModel.snapshot_id.desc()
            )
            .limit(1)
        )

        model = self.session.scalars(statement).first()

        if model is None:
            return None

        return self._to_domain(model)

    def get_earliest(
        self,
        player_knight_id: UUID
    ) -> KnightSnapshot | None:

        statement = (
            select(KnightSnapshotModel)
            .where(
                KnightSnapshotModel.player_knight_id
                == player_knight_id
            )
            .order_by(
                KnightSnapshotModel.recorded_at.asc(),
                KnightSnapshotModel.snapshot_id.asc()
            )
            .limit(1)
        )

        model = self.session.scalars(statement).first()

        if model is None:
            return None

        return self._to_domain(model)

    def find_by_period(
        self,
        player_knight_id: UUID,
        start: datetime,
        end: datetime
    ) -> list[KnightSnapshot]:

        if start.utcoffset() is None or end.utcoffset() is None:
            raise ValueError("Timezone is required")

        if start > end:
            raise ValueError("Start must not be after end")

        statement = (
            select(KnightSnapshotModel)
            .where(
                KnightSnapshotModel.player_knight_id
                == player_knight_id,
                KnightSnapshotModel.recorded_at >= start,
                KnightSnapshotModel.recorded_at <= end
            )
            .order_by(
                KnightSnapshotModel.recorded_at.asc(),
                KnightSnapshotModel.snapshot_id.asc()
            )
        )

        models = self.session.scalars(statement).all()

        return [
            self._to_domain(model)
            for model in models
        ]