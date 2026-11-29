from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.player_knight import PlayerKnight
from app.database.models.player_knight import PlayerKnightModel
from app.repositories.player_knight_repository import PlayerKnightRepository


class PostgresPlayerKnightRepository(PlayerKnightRepository):

    def __init__(self, session: Session):
        self.session = session

    @staticmethod
    def _to_domain(
        model: PlayerKnightModel
    ) -> PlayerKnight:

        return PlayerKnight(
            player_knight_id=model.player_knight_id,
            player_id=model.player_id,
            knight_id=model.knight_id
        )

    def save(self, player_knight: PlayerKnight) -> None:

        existing = self.find_by_player_and_knight(
            player_knight.player_id,
            player_knight.knight_id
        )

        if (
            existing is not None
            and existing.player_knight_id
            != player_knight.player_knight_id
        ):
            raise ValueError(
                "Player already owns this knight"
            )

        model = PlayerKnightModel(
            player_knight_id=player_knight.player_knight_id,
            player_id=player_knight.player_id,
            knight_id=player_knight.knight_id
        )

        self.session.merge(model)
        self.session.flush()

    def get_by_id(
        self,
        player_knight_id: UUID
    ) -> PlayerKnight | None:

        model = self.session.get(
            PlayerKnightModel,
            player_knight_id
        )

        if model is None:
            return None

        return self._to_domain(model)

    def get_all(self) -> list[PlayerKnight]:

        statement = select(PlayerKnightModel)

        models = self.session.scalars(statement).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def find_by_player(
        self,
        player_id: UUID
    ) -> list[PlayerKnight]:

        statement = select(PlayerKnightModel).where(
            PlayerKnightModel.player_id == player_id
        )

        models = self.session.scalars(statement).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def find_by_knight(
        self,
        knight_id: UUID
    ) -> list[PlayerKnight]:

        statement = select(PlayerKnightModel).where(
            PlayerKnightModel.knight_id == knight_id
        )

        models = self.session.scalars(statement).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def find_by_player_and_knight(
        self,
        player_id: UUID,
        knight_id: UUID
    ) -> PlayerKnight | None:

        statement = select(PlayerKnightModel).where(
            PlayerKnightModel.player_id == player_id,
            PlayerKnightModel.knight_id == knight_id
        )

        model = self.session.scalars(
            statement
        ).one_or_none()

        if model is None:
            return None

        return self._to_domain(model)