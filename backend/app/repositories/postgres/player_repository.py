from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.domain.player import Player
from app.database.models.player import PlayerModel
from app.repositories.player_repository import PlayerRepository


class PostgresPlayerRepository(PlayerRepository):

    def __init__(self, session: Session):
        self.session = session

    @staticmethod
    def _to_domain(model: PlayerModel) -> Player:

        return Player(
            player_id=model.player_id,
            server_id=model.server_id,
            name=model.name,
            alliance_id=model.alliance_id
        )

    def save(self, player: Player) -> None:

        model = PlayerModel(
            player_id=player.player_id,
            server_id=player.server_id,
            name=player.name,
            alliance_id=player.alliance_id
        )

        self.session.merge(model)
        self.session.flush()

    def get_by_id(
        self,
        player_id: UUID
    ) -> Player | None:

        model = self.session.get(
            PlayerModel,
            player_id
        )

        if model is None:
            return None

        return self._to_domain(model)

    def get_all(self) -> list[Player]:

        statement = select(PlayerModel)

        models = self.session.scalars(statement).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def find_by_server(
        self,
        server_id: UUID
    ) -> list[Player]:

        statement = select(PlayerModel).where(
            PlayerModel.server_id == server_id
        )

        models = self.session.scalars(statement).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def find_by_alliance(
        self,
        alliance_id: UUID
    ) -> list[Player]:

        statement = select(PlayerModel).where(
            PlayerModel.alliance_id == alliance_id
        )

        models = self.session.scalars(statement).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def search_by_name(
        self,
        name: str
    ) -> list[Player]:

        name = name.strip()

        if not name:
            return []

        statement = select(PlayerModel).where(
            func.lower(PlayerModel.name).contains(
                name.lower(),
                autoescape=True
            )
        )

        models = self.session.scalars(statement).all()

        return [
            self._to_domain(model)
            for model in models
        ]