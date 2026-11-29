from uuid import uuid4
from dataclasses import replace

import pytest
from sqlalchemy.exc import IntegrityError

from app.domain.alliance import Alliance
from app.repositories.postgres import PostgresAllianceRepository


@pytest.fixture
def repository(db_session):
    return PostgresAllianceRepository(db_session)


def test_get_alliance(repository, saved_alliance):
    assert repository.get_by_id(
        saved_alliance.alliance_id
    ) == saved_alliance


def test_get_unknown_alliance(repository):
    assert repository.get_by_id(uuid4()) is None


def test_get_all_alliances(repository, saved_alliance):
    assert saved_alliance in repository.get_all()


def test_find_by_server(repository, saved_alliance):
    assert saved_alliance in repository.find_by_server(
        saved_alliance.server_id
    )


def test_find_by_tag(repository, saved_alliance):
    assert repository.find_by_tag(
        saved_alliance.server_id,
        saved_alliance.tag
    ) == saved_alliance


def test_find_case_insensitive(repository, saved_alliance):
    assert repository.find_by_tag(
        saved_alliance.server_id,
        saved_alliance.tag.lower()
    ) == saved_alliance


def test_update_alliance(repository, saved_alliance):
    updated = replace(
        saved_alliance,
        name="New Alliance"
    )

    repository.save(updated)

    assert repository.get_by_id(
        updated.alliance_id
    ) == updated


def test_invalid_server(repository):
    alliance = Alliance(
        alliance_id=uuid4(),
        server_id=uuid4(),
        name="Invalid Alliance",
        tag="INV"
    )

    with pytest.raises(IntegrityError):
        repository.save(alliance)


def test_duplicate_tag(repository, saved_alliance):
    duplicate = replace(
        saved_alliance,
        alliance_id=uuid4()
    )

    with pytest.raises(IntegrityError):
        repository.save(duplicate)