from uuid import uuid4

import pytest

from app.domain.server import Server

from app.services.alliance_service import AllianceService

from app.repositories.memory.alliance_repository import (
    InMemoryAllianceRepository
)

from app.repositories.memory.server_repository import (
    InMemoryServerRepository
)


@pytest.fixture
def server_repository():
    return InMemoryServerRepository()


@pytest.fixture
def service(server_repository):
    return AllianceService(
        InMemoryAllianceRepository(),
        server_repository
    )


@pytest.fixture
def server(server_repository):

    server = Server(
        server_id=uuid4(),
        number=326,
        prefix="MS",
        region="Europe"
    )

    server_repository.save(server)

    return server


@pytest.fixture
def alliance(service, server):

    return service.create_alliance(
        server.server_id,
        "Sunshine Kingdom",
        "SUN"
    )


def test_create_alliance(service, server):

    alliance = service.create_alliance(
        server.server_id,
        "Sunshine Kingdom",
        "SUN"
    )

    assert alliance.name == "Sunshine Kingdom"
    assert alliance.tag == "SUN"
    assert alliance.server_id == server.server_id


def test_alliance_is_saved(service, alliance):

    assert service.get_alliance(
        alliance.alliance_id
    ) == alliance


def test_create_alliance_unknown_server(service):

    with pytest.raises(LookupError):
        service.create_alliance(
            uuid4(),
            "Sunshine Kingdom",
            "SUN"
        )


def test_duplicate_tag(service, alliance):

    with pytest.raises(ValueError):
        service.create_alliance(
            alliance.server_id,
            "Another Alliance",
            "SUN"
        )


def test_duplicate_tag_case_insensitive(service, alliance):

    with pytest.raises(ValueError):
        service.create_alliance(
            alliance.server_id,
            "Another Alliance",
            "sun"
        )


def test_same_tag_different_servers(
    service,
    alliance,
    server_repository
):

    second_server = Server(
        server_id=uuid4(),
        number=215,
        prefix="MS",
        region="Europe"
    )

    server_repository.save(second_server)

    service.create_alliance(
        second_server.server_id,
        "Second Alliance",
        "SUN"
    )

    assert service.get_alliance_count() == 2


def test_get_unknown_alliance(service):

    with pytest.raises(LookupError):
        service.get_alliance(uuid4())


def test_get_all_alliances(service, alliance):

    assert service.get_all_alliances() == [alliance]


def test_alliances_are_sorted(service, server):

    service.create_alliance(
        server.server_id, "Zebra", "ZEB"
    )

    service.create_alliance(
        server.server_id, "Alpha", "ALP"
    )

    service.create_alliance(
        server.server_id, "Moon", "MON"
    )

    result = service.get_all_alliances()

    assert [a.name for a in result] == [
        "Alpha",
        "Moon",
        "Zebra"
    ]


def test_get_alliances_by_server(service, alliance):

    assert service.get_alliances_by_server(
        alliance.server_id
    ) == [alliance]


def test_unknown_server_alliances(service):

    assert service.get_alliances_by_server(
        uuid4()
    ) == []


def test_find_alliance(service, alliance):

    assert service.find_alliance(
        alliance.server_id,
        "SUN"
    ) == alliance


def test_find_case_insensitive(service, alliance):

    assert service.find_alliance(
        alliance.server_id,
        "sun"
    ) == alliance


def test_find_unknown_alliance(service, server):

    assert service.find_alliance(
        server.server_id,
        "XYZ"
    ) is None


def test_rename_alliance(service, alliance):

    updated = service.rename_alliance(
        alliance.alliance_id,
        "New Kingdom"
    )

    assert updated.name == "New Kingdom"
    assert updated.alliance_id == alliance.alliance_id

    assert service.get_alliance(
        alliance.alliance_id
    ) == updated


def test_change_alliance_tag(service, alliance):

    updated = service.change_alliance_tag(
        alliance.alliance_id,
        "NEW"
    )

    assert updated.tag == "NEW"

    assert service.find_alliance(
        alliance.server_id,
        "NEW"
    ) == updated


def test_change_to_existing_tag(service, alliance):

    service.create_alliance(
        alliance.server_id,
        "Moon Kingdom",
        "MON"
    )

    with pytest.raises(ValueError):
        service.change_alliance_tag(
            alliance.alliance_id,
            "MON"
        )


def test_change_to_same_tag(service, alliance):

    updated = service.change_alliance_tag(
        alliance.alliance_id,
        alliance.tag
    )

    assert updated == alliance


def test_search_by_name(service, alliance):

    assert service.search_alliances(
        "Sunshine"
    ) == [alliance]


def test_search_by_tag(service, alliance):

    assert service.search_alliances(
        "SUN"
    ) == [alliance]


def test_search_case_insensitive(service, alliance):

    assert service.search_alliances(
        "sunshine"
    ) == [alliance]


def test_search_no_results(service, alliance):

    assert service.search_alliances(
        "Unknown"
    ) == []


def test_search_empty_query(service, alliance):

    assert service.search_alliances("") == []


def test_empty_alliance_count(service):

    assert service.get_alliance_count() == 0


def test_alliance_count(service, alliance):

    assert service.get_alliance_count() == 1


@pytest.mark.parametrize("name", ["", "   ", None])
def test_invalid_alliance_name(service, server, name):

    with pytest.raises(ValueError):
        service.create_alliance(
            server.server_id,
            name,
            "SUN"
        )


@pytest.mark.parametrize("tag", ["", "   ", None])
def test_invalid_alliance_tag(service, server, tag):

    with pytest.raises(ValueError):
        service.create_alliance(
            server.server_id,
            "Sunshine Kingdom",
            tag
        )