from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.domain.alliance import Alliance
from app.database.models.alliance import AllianceModel
from app.repositories.alliance_repository import AllianceRepository


class PostgresAllianceRepository(AllianceRepository):

    def __init__(self, session: Session):
        self.session = session

    @staticmethod
    def _to_domain(model: AllianceModel) -> Alliance:

        return Alliance(
            alliance_id=model.alliance_id,
            server_id=model.server_id,
            name=model.name,
            tag=model.tag
        )

    def save(self, alliance: Alliance) -> None:

        model = AllianceModel(
            alliance_id=alliance.alliance_id,
            server_id=alliance.server_id,
            name=alliance.name,
            tag=alliance.tag
        )

        self.session.merge(model)
        self.session.flush()

    def get_by_id(
        self,
        alliance_id: UUID
    ) -> Alliance | None:

        model = self.session.get(
            AllianceModel,
            alliance_id
        )

        if model is None:
            return None

        return self._to_domain(model)

    def get_all(self) -> list[Alliance]:

        statement = select(AllianceModel)

        models = self.session.scalars(statement).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def find_by_server(
        self,
        server_id: UUID
    ) -> list[Alliance]:

        statement = select(AllianceModel).where(
            AllianceModel.server_id == server_id
        )

        models = self.session.scalars(statement).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def find_by_tag(
        self,
        server_id: UUID,
        tag: str
    ) -> Alliance | None:

        statement = select(AllianceModel).where(
            AllianceModel.server_id == server_id,
            func.lower(AllianceModel.tag) == tag.lower()
        )

        model = self.session.scalars(
            statement
        ).one_or_none()

        if model is None:
            return None

        return self._to_domain(model)