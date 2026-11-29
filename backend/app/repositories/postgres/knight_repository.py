from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.domain.knight import Knight
from app.database.models.knight import KnightModel
from app.repositories.knight_repository import KnightRepository


class PostgresKnightRepository(KnightRepository):

    def __init__(self, session: Session):
        self.session = session

    @staticmethod
    def _to_domain(model: KnightModel) -> Knight:

        return Knight(
            knight_id=model.knight_id,
            name=model.name,
            category=model.category,
            base_stars=model.base_stars
        )

    def save(self, knight: Knight) -> None:

        model = KnightModel(
            knight_id=knight.knight_id,
            name=knight.name,
            category=knight.category,
            base_stars=knight.base_stars
        )

        self.session.merge(model)
        self.session.flush()

    def get_by_id(
        self,
        knight_id: UUID
    ) -> Knight | None:

        model = self.session.get(
            KnightModel,
            knight_id
        )

        if model is None:
            return None

        return self._to_domain(model)

    def get_all(self) -> list[Knight]:

        statement = select(KnightModel)

        models = self.session.scalars(statement).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def find_by_name(
        self,
        name: str
    ) -> Knight | None:

        statement = select(KnightModel).where(
            func.lower(KnightModel.name) == name.lower()
        )

        model = self.session.scalars(
            statement
        ).one_or_none()

        if model is None:
            return None

        return self._to_domain(model)

    def find_by_category(
        self,
        category: str
    ) -> list[Knight]:

        statement = select(KnightModel).where(
            func.lower(KnightModel.category)
            == category.lower()
        )

        models = self.session.scalars(statement).all()

        return [
            self._to_domain(model)
            for model in models
        ]