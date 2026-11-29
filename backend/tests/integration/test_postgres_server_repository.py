from uuid import uuid4
from dataclasses import replace

import pytest
from sqlalchemy.exc import IntegrityError

from app.domain.server import Server
from app.repositories.postgres import PostgresServerRepository


@pytest.fixture
def repository(db_session):
    return PostgresServerRepository(db_session)


def test_save_and_get_server(repository, saved_server):
    assert repository.get_by_id(
        saved_server.server_id
    ) == saved_server


def test_get_unknown_server(repository):
    assert repository.get_by_id(uuid4()) is None


def test_get_all_servers(repository, saved_server):
    assert saved_server in repository.get_all()


def test_find_by_name(repository, saved_server):
    assert repository.find_by_name(
        "MS-326", "Europe"
    ) == saved_server


def test_find_case_insensitive(repository, saved_server):
    assert repository.find_by_name(
        "ms-326", "europe"
    ) == saved_server


def test_find_wrong_region(repository, saved_server):
    assert repository.find_by_name(
        "MS-326", "Asia"
    ) is None


def test_update_server(repository, saved_server):
    updated = replace(
        saved_server,
        region="Updated Region"
    )

    repository.save(updated)

    assert repository.get_by_id(
        updated.server_id
    ) == updated


def test_duplicate_server(repository, saved_server):
    duplicate = replace(
        saved_server,
        server_id=uuid4()
    )

    with pytest.raises(IntegrityError):
        repository.save(duplicate)