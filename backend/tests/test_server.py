from uuid import uuid4

import pytest

from app.domain.server import Server


def test_create_valid_server():
    server_id = uuid4()

    server = Server(
        server_id=server_id,
        number=326,
        prefix="MS",
        region="EU"
    )

    assert server.server_id == server_id
    assert server.number == 326
    assert server.prefix == "MS"
    assert server.region == "EU"


def test_server_name():
    server = Server(uuid4(), 326, "MS", "EU")

    assert server.name == "MS-326"


def test_invalid_server_id():
    with pytest.raises(ValueError):
        Server("invalid-id", 326, "MS", "EU")


@pytest.mark.parametrize("number", [0, -1, 1.5, "326", True])
def test_invalid_server_number(number):
    with pytest.raises(ValueError):
        Server(uuid4(), number, "MS", "EU")


@pytest.mark.parametrize("prefix", ["", " ", None])
def test_invalid_server_prefix(prefix):
    with pytest.raises(ValueError):
        Server(uuid4(), 326, prefix, "EU")


@pytest.mark.parametrize("region", ["", " ", None])
def test_invalid_server_region(region):
    with pytest.raises(ValueError):
        Server(uuid4(), 326, "MS", region)
