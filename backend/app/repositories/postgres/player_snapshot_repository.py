from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.player_snapshot import PlayerSnapshot
from app.database.models.player_snapshot import PlayerSnapshotModel
from app.repositories.player_snapshot_repository import (
    PlayerSnapshotRepository
)


class PostgresPlayerSnapshotRepository(PlayerSnapshotRepository):

    def __init__(self, session: Session):
        self.session = session

    @staticmethod
    def _to_domain(model: PlayerSnapshotModel) -> PlayerSnapshot:

        return PlayerSnapshot(
            snapshot_id=model.snapshot_id,
            player_id=model.player_id,
            server_id=model.server_id,
            player_name=model.player_name,
            state_power=model.state_power,
            recorded_at=model.recorded_at,
            alliance_id=model.alliance_id,
            vip_level=model.vip_level,
            rank=model.rank
        )

    def save(self, snapshot: PlayerSnapshot) -> None:

        existing = self.get_by_id(snapshot.snapshot_id)

        if existing is not None:
            if existing != snapshot:
                raise ValueError(
                    "Existing snapshots cannot be modified"
                )
            return

        model = PlayerSnapshotModel(
            snapshot_id=snapshot.snapshot_id,
            player_id=snapshot.player_id,
            server_id=snapshot.server_id,
            player_name=snapshot.player_name,
            state_power=snapshot.state_power,
            recorded_at=snapshot.recorded_at,
            alliance_id=snapshot.alliance_id,
            vip_level=snapshot.vip_level,
            rank=snapshot.rank
        )

        self.session.add(model)
        self.session.flush()

    def get_by_id(
        self,
        snapshot_id: UUID
    ) -> PlayerSnapshot | None:

        model = self.session.get(
            PlayerSnapshotModel,
            snapshot_id
        )

        if model is None:
            return None

        return self._to_domain(model)

    def find_by_player(
        self,
        player_id: UUID
    ) -> list[PlayerSnapshot]:

        statement = (
            select(PlayerSnapshotModel)
            .where(PlayerSnapshotModel.player_id == player_id)
            .order_by(
                PlayerSnapshotModel.recorded_at.asc(),
                PlayerSnapshotModel.snapshot_id.asc()
            )
        )

        models = self.session.scalars(statement).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def get_latest(
        self,
        player_id: UUID
    ) -> PlayerSnapshot | None:

        statement = (
            select(PlayerSnapshotModel)
            .where(PlayerSnapshotModel.player_id == player_id)
            .order_by(
                PlayerSnapshotModel.recorded_at.desc(),
                PlayerSnapshotModel.snapshot_id.desc()
            )
            .limit(1)
        )

        model = self.session.scalars(statement).first()

        if model is None:
            return None

        return self._to_domain(model)

    def get_earliest(
        self,
        player_id: UUID
    ) -> PlayerSnapshot | None:

        statement = (
            select(PlayerSnapshotModel)
            .where(PlayerSnapshotModel.player_id == player_id)
            .order_by(
                PlayerSnapshotModel.recorded_at.asc(),
                PlayerSnapshotModel.snapshot_id.asc()
            )
            .limit(1)
        )

        model = self.session.scalars(statement).first()

        if model is None:
            return None

        return self._to_domain(model)

    def find_by_period(
        self,
        player_id: UUID,
        start: datetime,
        end: datetime
    ) -> list[PlayerSnapshot]:

        if start.utcoffset() is None or end.utcoffset() is None:
            raise ValueError("Timezone is required")

        if start > end:
            raise ValueError("Start must not be after end")

        statement = (
            select(PlayerSnapshotModel)
            .where(
                PlayerSnapshotModel.player_id == player_id,
                PlayerSnapshotModel.recorded_at >= start,
                PlayerSnapshotModel.recorded_at <= end
            )
            .order_by(
                PlayerSnapshotModel.recorded_at.asc(),
                PlayerSnapshotModel.snapshot_id.asc()
            )
        )

        models = self.session.scalars(statement).all()

        return [
            self._to_domain(model)
            for model in models
        ]