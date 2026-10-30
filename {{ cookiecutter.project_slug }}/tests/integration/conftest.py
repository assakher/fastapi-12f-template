from __future__ import annotations

from fastapi.testclient import TestClient
from pytest import fixture

from app.application import application


@fixture(scope="session", autouse=True)
def test_app():
    with TestClient(app=application) as tc:
        yield tc
