from datetime import datetime, timedelta, timezone
from uuid import uuid4

from app.database.session import SessionLocal

from app.domain.player_snapshot import PlayerSnapshot
from app.domain.knight_snapshot import KnightSnapshot
from app.domain.knight_tier import KnightTier

from app.repositories.postgres import (
    PostgresServerRepository,
    PostgresPlayerRepository,
    PostgresPlayerKnightRepository,
    PostgresPlayerSnapshotRepository,
    PostgresKnightSnapshotRepository
)


def seed_demo_snapshots():

    with SessionLocal() as session:

        server_repo = PostgresServerRepository(session)
        player_repo = PostgresPlayerRepository(session)
        player_knight_repo = PostgresPlayerKnightRepository(session)
        player_snapshot_repo = PostgresPlayerSnapshotRepository(session)
        knight_snapshot_repo = PostgresKnightSnapshotRepository(session)

        server = server_repo.find_by_name(
            "DEMO-9999",
            "Demo"
        )

        if server is None:
            print("Run seed_demo_data.py first.")
            return

        players = player_repo.find_by_server(server.server_id)

        player = next(
            (p for p in players if p.name == "Demo Sunshine"),
            None
        )

        if player is None:
            print("Demo player not found.")
            return

        player_knights = player_knight_repo.find_by_player(
            player.player_id
        )

        if not player_knights:
            print("No demo knights found.")
            return

        player_knight = player_knights[0]

        if (
            player_snapshot_repo.get_latest(player.player_id)
            is not None
            or knight_snapshot_repo.get_latest(
                player_knight.player_knight_id
            ) is not None
        ):
            print("Demo snapshots already exist.")
            return

        now = datetime.now(timezone.utc)

        try:

            for week in range(8):

                recorded_at = now - timedelta(
                    weeks=7 - week
                )

                player_snapshot = PlayerSnapshot(
                    snapshot_id=uuid4(),
                    player_id=player.player_id,
                    server_id=player.server_id,
                    player_name=player.name,
                    alliance_id=player.alliance_id,
                    state_power=12_000_000_000 + week * 800_000_000,
                    vip_level=10,
                    rank=20 - week,
                    recorded_at=recorded_at
                )

                player_snapshot_repo.save(player_snapshot)

                knight_snapshot = KnightSnapshot(
                    snapshot_id=uuid4(),
                    player_knight_id=player_knight.player_knight_id,
                    recorded_at=recorded_at,
                    knight_power=900_000_000 + week * 75_000_000,
                    total_talents=18_000 + week * 600,
                    total_attributes=5_000_000_000 + week * 400_000_000,
                    level=500,
                    tier=KnightTier.SUPREME_3
                )

                knight_snapshot_repo.save(knight_snapshot)

            session.commit()

            print("Demo snapshots successfully created!")
            print("Player snapshots: 8")
            print("Knight snapshots: 8")

        except Exception:
            session.rollback()
            raise


if __name__ == "__main__":
    seed_demo_snapshots()