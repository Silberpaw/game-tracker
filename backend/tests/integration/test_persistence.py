from uuid import uuid4

from sqlalchemy.orm import Session

from app.domain.server import Server
from app.database.models.server import ServerModel
from app.repositories.postgres import PostgresServerRepository


def test_server_persists_across_sessions(test_engine):

    server = Server(
        server_id=uuid4(),
        number=999999,
        prefix="TEST",
        region=str(uuid4())
    )

    try:
        # First session: save and commit
        with Session(test_engine) as session:
            repository = PostgresServerRepository(session)
            repository.save(server)
            session.commit()

        # Second session: retrieve stored data
        with Session(test_engine) as session:
            repository = PostgresServerRepository(session)
            result = repository.get_by_id(server.server_id)

            assert result == server

    finally:
        # Remove committed test data
        with Session(test_engine) as session:
            model = session.get(
                ServerModel,
                server.server_id
            )

            if model is not None:
                session.delete(model)
                session.commit()