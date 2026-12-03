"""Проверка каркаса API: healthcheck и единый формат ошибок. Без БД."""

from fastapi.testclient import TestClient

from giss.main import create_app


def test_health_returns_ok() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_unknown_route_uses_error_format() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/api/v1/does-not-exist")

    assert response.status_code == 404
    body = response.json()
    assert body["code"] == "not_found"
    assert isinstance(body["detail"], str)
