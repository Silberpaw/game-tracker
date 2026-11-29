from uuid import uuid4

import pytest

from app.services.server_service import ServerService
from app.repositories.memory.server_repository import (
    InMemoryServerRepository
)


@pytest.fixture
def service():
    repository = InMemoryServerRepository()
    return ServerService(repository)


def test_create_server(service):
    server = service.create_server(
        326, "MS", "Europe"
    )

    assert server.number == 326
    assert server.prefix == "MS"
    assert server.region == "Europe"
    assert server.name == "MS-326"


def test_created_server_is_saved(service):
    server = service.create_server(
        326, "MS", "Europe"
    )

    assert service.get_server(
        server.server_id
    ) == server


def test_duplicate_server(service):
    service.create_server(326, "MS", "Europe")

    with pytest.raises(ValueError):
        service.create_server(326, "MS", "Europe")


def test_duplicate_case_insensitive(service):
    service.create_server(326, "MS", "Europe")

    with pytest.raises(ValueError):
        service.create_server(326, "ms", "europe")


def test_same_number_different_region(service):
    service.create_server(326, "MS", "Europe")
    service.create_server(326, "MS", "Asia")

    assert service.get_server_count() == 2


def test_same_number_different_prefix(service):
    service.create_server(326, "MS", "Europe")
    service.create_server(326, "S", "Europe")

    assert service.get_server_count() == 2


def test_get_unknown_server(service):
    with pytest.raises(LookupError):
        service.get_server(uuid4())


def test_get_all_servers(service):
    service.create_server(326, "MS", "Europe")
    service.create_server(215, "MS", "Europe")

    assert len(service.get_all_servers()) == 2


def test_servers_are_sorted(service):
    service.create_server(326, "MS", "Europe")
    service.create_server(215, "MS", "Europe")
    service.create_server(82, "MS", "Europe")

    servers = service.get_all_servers()

    assert [server.number for server in servers] == [
        82, 215, 326
    ]


def test_find_server(service):
    server = service.create_server(
        326, "MS", "Europe"
    )

    assert service.find_server(
        "MS-326", "Europe"
    ) == server


def test_find_server_case_insensitive(service):
    server = service.create_server(
        326, "MS", "Europe"
    )

    assert service.find_server(
        "ms-326", "europe"
    ) == server


def test_find_unknown_server(service):
    assert service.find_server(
        "MS-999", "Europe"
    ) is None


def test_filter_by_region(service):
    european = service.create_server(
        326, "MS", "Europe"
    )

    service.create_server(215, "MS", "Asia")

    assert service.get_servers_by_region(
        "Europe"
    ) == [european]


def test_filter_region_case_insensitive(service):
    server = service.create_server(
        326, "MS", "Europe"
    )

    assert service.get_servers_by_region(
        "europe"
    ) == [server]


def test_unknown_region(service):
    assert service.get_servers_by_region(
        "Unknown"
    ) == []


def test_empty_server_count(service):
    assert service.get_server_count() == 0


def test_server_count(service):
    service.create_server(326, "MS", "Europe")
    service.create_server(215, "MS", "Europe")

    assert service.get_server_count() == 2


@pytest.mark.parametrize("number", [0, -1, True])
def test_invalid_server_number(service, number):
    with pytest.raises(ValueError):
        service.create_server(
            number, "MS", "Europe"
        )