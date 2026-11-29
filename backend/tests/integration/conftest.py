from pathlib import Path
from uuid import uuid4

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.config import Settings
from app.database.base import Base

import app.database.models


@pytest.fixture(scope="session")
def test_engine():

    env_file = (
        Path(__file__).resolve().parents[2] / ".env.test"
    )

    if not env_file.is_file():
        pytest.fail("Missing .env.test configuration")

    settings = Settings(_env_file=env_file)

    if settings.DB_NAME != "game_tracker_test":
        raise RuntimeError(
            "Integration tests require game_tracker_test"
        )

    engine = create_engine(
        settings.database_url,
        pool_pre_ping=True
    )

    try:
        Base.metadata.create_all(engine)
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def db_session(test_engine):

    connection = test_engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        autoflush=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint"
    )

    try:
        yield session

    finally:
        session.close()

        if transaction.is_active:
            transaction.rollback()

        connection.close()

        from uuid import uuid4

from app.domain.server import Server
from app.domain.alliance import Alliance
from app.domain.player import Player
from app.domain.knight import Knight
from app.domain.player_knight import PlayerKnight

from app.repositories.postgres import (
    PostgresServerRepository,
    PostgresAllianceRepository,
    PostgresPlayerRepository,
    PostgresKnightRepository,
    PostgresPlayerKnightRepository
)


@pytest.fixture
def saved_server(db_session):
    server = Server(
        server_id=uuid4(),
        number=326,
        prefix="MS",
        region="Europe"
    )

    PostgresServerRepository(db_session).save(server)
    return server


@pytest.fixture
def saved_alliance(db_session, saved_server):
    alliance = Alliance(
        alliance_id=uuid4(),
        server_id=saved_server.server_id,
        name="Test Alliance",
        tag="TST"
    )

    PostgresAllianceRepository(db_session).save(alliance)
    return alliance


@pytest.fixture
def saved_player(db_session, saved_server, saved_alliance):
    player = Player(
        player_id=uuid4(),
        server_id=saved_server.server_id,
        name="Test Sunshine",
        alliance_id=saved_alliance.alliance_id
    )

    PostgresPlayerRepository(db_session).save(player)
    return player


@pytest.fixture
def saved_knight(db_session):
    knight = Knight(
        knight_id=uuid4(),
        name="Shakespeare",
        category="Scholars",
        base_stars=6
    )

    PostgresKnightRepository(db_session).save(knight)
    return knight


@pytest.fixture
def saved_player_knight(db_session, saved_player, saved_knight):
    player_knight = PlayerKnight(
        player_knight_id=uuid4(),
        player_id=saved_player.player_id,
        knight_id=saved_knight.knight_id
    )

    PostgresPlayerKnightRepository(db_session).save(player_knight)
    return player_knight