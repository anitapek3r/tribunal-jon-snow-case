import socket
from collections.abc import Iterator
from typing import Any, NoReturn

import pytest


@pytest.fixture(autouse=True)
def no_network(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Automated tests never call a paid model, so any connection is an error.

    The engine records an error of its client, so each try is also checked after the test.
    """
    tries = []

    def refuse(*_: Any, **__: Any) -> NoReturn:
        tries.append(1)
        raise AssertionError("a test tried to reach the network")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    yield
    assert not tries, "a test tried to reach the network"
