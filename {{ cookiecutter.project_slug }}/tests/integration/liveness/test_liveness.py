from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastapi.testclient import TestClient


def test_liveness(test_app: TestClient):
    resp = test_app.get("/system/liveness")
    assert resp.status_code == 200, resp.text


def test_readiness(test_app: TestClient):
    resp = test_app.get("/system/readiness")
    assert resp.status_code == 200, resp.text
