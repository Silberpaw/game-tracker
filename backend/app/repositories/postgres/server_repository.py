from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.domain.server import Server
from app.database.models.server import ServerModel
from app.repositories.server_repository import ServerRepository


class PostgresServerRepository(ServerRepository):

    def __init__(self, session: Session):
        self.session = session

    @staticmethod
    def _to_domain(model: ServerModel) -> Server:
        return Server(
            server_id=model.server_id,
            number=model.number,
            prefix=model.prefix,
            region=model.region
        )

    def save(self, server: Server) -> None:

        model = ServerModel(
            server_id=server.server_id,
            number=server.number,
            prefix=server.prefix,
            region=server.region
        )

        self.session.merge(model)
        self.session.flush()

    def get_by_id(self, server_id: UUID) -> Server | None:

        model = self.session.get(ServerModel, server_id)

        if model is None:
            return None

        return self._to_domain(model)

    def get_all(self) -> list[Server]:

        statement = select(ServerModel)

        models = self.session.scalars(statement).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def find_by_name(
        self,
        name: str,
        region: str
    ) -> Server | None:

        statement = select(ServerModel).where(
            func.lower(
                func.concat(
                    ServerModel.prefix,
                    "-",
                    ServerModel.number
                )
            ) == name.lower(),
            func.lower(ServerModel.region) == region.lower()
        )

        model = self.session.scalars(
            statement
        ).one_or_none()

        if model is None:
            return None

        return self._to_domain(model)