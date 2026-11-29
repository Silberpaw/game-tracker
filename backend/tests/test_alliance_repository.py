from uuid import uuid4

import pytest

from app.domain.alliance import Alliance
from app.repositories.memory.alliance_repository import (
    InMemoryAllianceRepository
)


@pytest.fixture
def repository():
    return InMemoryAllianceRepository()


@pytest.fixture
def alliance():
    return Alliance(
        uuid4(), uuid4(), "Dragon Knights", "DK"
    )


def test_save_alliance(repository, alliance):
    repository.save(alliance)

    assert repository.get_by_id(alliance.alliance_id) == alliance


def test_unknown_alliance(repository):
    assert repository.get_by_id(uuid4()) is None


def test_empty_repository(repository):
    assert repository.get_all() == []


def test_get_all(repository, alliance):
    repository.save(alliance)

    assert repository.get_all() == [alliance]


def test_find_by_server(repository, alliance):
    repository.save(alliance)

    assert repository.find_by_server(alliance.server_id) == [alliance]


def test_unknown_server(repository):
    assert repository.find_by_server(uuid4()) == []


def test_find_by_tag(repository, alliance):
    repository.save(alliance)

    assert repository.find_by_tag(alliance.server_id, "DK") == alliance


def test_case_insensitive_tag(repository, alliance):
    repository.save(alliance)

    assert repository.find_by_tag(alliance.server_id, "dk") == alliance


def test_same_tag_different_server(repository, alliance):
    repository.save(alliance)

    assert repository.find_by_tag(uuid4(), "DK") is None


def test_unknown_tag(repository, alliance):
    repository.save(alliance)

    assert repository.find_by_tag(alliance.server_id, "XYZ") is None
