from uuid import uuid4

import pytest

from app.domain.alliance import Alliance


def test_create_valid_alliance():
    alliance_id = uuid4()
    server_id = uuid4()

    alliance = Alliance(
        alliance_id=alliance_id,
        server_id=server_id,
        name="Dragon Knights",
        tag="DK"
    )

    assert alliance.alliance_id == alliance_id
    assert alliance.server_id == server_id
    assert alliance.name == "Dragon Knights"
    assert alliance.tag == "DK"


def test_alliance_display_name():
    alliance = Alliance(
        uuid4(), uuid4(), "Dragon Knights", "DK"
    )

    assert alliance.display_name == "(DK) Dragon Knights"


def test_invalid_alliance_id():
    with pytest.raises(ValueError):
        Alliance("invalid", uuid4(), "Dragon Knights", "DK")


def test_invalid_server_id():
    with pytest.raises(ValueError):
        Alliance(uuid4(), "invalid", "Dragon Knights", "DK")


@pytest.mark.parametrize("name", ["", " ", None])
def test_invalid_alliance_name(name):
    with pytest.raises(ValueError):
        Alliance(uuid4(), uuid4(), name, "DK")


@pytest.mark.parametrize("tag", ["", " ", None])
def test_invalid_alliance_tag(tag):
    with pytest.raises(ValueError):
        Alliance(uuid4(), uuid4(), "Dragon Knights", tag)
