from uuid import uuid4

import pytest

from app.domain.server import Server
from app.repositories.memory.server_repository import (
    InMemoryServerRepository
)


@pytest.fixture
def repository():
    return InMemoryServerRepository()


@pytest.fixture
def server():
    return Server(uuid4(), 326, "MS", "EU")


def test_save_server(repository, server):
    repository.save(server)

    assert repository.get_by_id(server.server_id) == server


def test_get_unknown_server(repository):
    assert repository.get_by_id(uuid4()) is None


def test_empty_repository(repository):
    assert repository.get_all() == []


def test_get_all_servers(repository, server):
    second = Server(uuid4(), 120, "MS", "EU")

    repository.save(server)
    repository.save(second)

    assert len(repository.get_all()) == 2


def test_find_by_name(repository, server):
    repository.save(server)

    result = repository.find_by_name("MS-326", "EU")

    assert result == server


def test_find_by_name_case_insensitive(repository, server):
    repository.save(server)

    result = repository.find_by_name("ms-326", "eu")

    assert result == server


def test_find_unknown_server(repository):
    assert repository.find_by_name("MS-999", "EU") is None


def test_find_server_wrong_region(repository, server):
    repository.save(server)

    assert repository.find_by_name("MS-326", "US") is None


def test_update_server(repository, server):
    repository.save(server)

    updated = Server(
        server.server_id,
        326,
        "MS",
        "US"
    )

    repository.save(updated)

    assert repository.get_by_id(server.server_id) == updated
    assert len(repository.get_all()) == 1
