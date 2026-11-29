from uuid import uuid4

from app.database.session import SessionLocal

from app.domain.server import Server
from app.domain.alliance import Alliance
from app.domain.player import Player
from app.domain.knight import Knight
from app.domain.player_knight import PlayerKnight

from app.repositories.postgres.server_repository import (
    PostgresServerRepository
)
from app.repositories.postgres.alliance_repository import (
    PostgresAllianceRepository
)
from app.repositories.postgres.player_repository import (
    PostgresPlayerRepository
)
from app.repositories.postgres.knight_repository import (
    PostgresKnightRepository
)
from app.repositories.postgres.player_knight_repository import (
    PostgresPlayerKnightRepository
)


def seed_demo_data():

    with SessionLocal() as session:

        server_repository = PostgresServerRepository(session)
        alliance_repository = PostgresAllianceRepository(session)
        player_repository = PostgresPlayerRepository(session)
        knight_repository = PostgresKnightRepository(session)
        player_knight_repository = PostgresPlayerKnightRepository(
            session
        )

        try:

            server = server_repository.find_by_name(
                "DEMO-9999",
                "Demo"
            )

            if server is not None:
                print("Demo data already exists.")
                return

            server = Server(
                server_id=uuid4(),
                number=9999,
                prefix="DEMO",
                region="Demo"
            )

            server_repository.save(server)

            alliance = Alliance(
                alliance_id=uuid4(),
                server_id=server.server_id,
                name="Sunshine Kingdom",
                tag="SUN"
            )

            alliance_repository.save(alliance)

            player = Player(
                player_id=uuid4(),
                server_id=server.server_id,
                name="Demo Sunshine",
                alliance_id=alliance.alliance_id
            )

            player_repository.save(player)

            knight = knight_repository.find_by_name(
                "Shakespeare"
            )

            if knight is None:

                knight = Knight(
                    knight_id=uuid4(),
                    name="Shakespeare"
                )

                knight_repository.save(knight)

            player_knight = PlayerKnight(
                player_knight_id=uuid4(),
                player_id=player.player_id,
                knight_id=knight.knight_id
            )

            player_knight_repository.save(player_knight)

            session.commit()

            print("Demo data successfully created!")
            print(f"Server: {server.name}")
            print(f"Alliance: {alliance.name}")
            print(f"Player: {player.name}")
            print(f"Knight: {knight.name}")

        except Exception:

            session.rollback()
            raise


if __name__ == "__main__":
    seed_demo_data()