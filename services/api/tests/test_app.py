import json
import threading
import time

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from safebuy_api import health
from safebuy_api.config import Settings
from safebuy_api.health import get_checks
from safebuy_api.main import create_app


@pytest.fixture
def client() -> TestClient:
    # Nothing connects until a readiness check runs, and tests replace those.
    settings = Settings(
        environment="test",
        database_url=SecretStr("postgresql+psycopg://user:db-password@db.invalid/safebuy"),
        redis_url=SecretStr("redis://redis.invalid:6379/0"),
    )
    return TestClient(create_app(settings))


def test_health_does_not_depend_on_other_services(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["X-Request-ID"]


def test_ready_when_everything_responds(client: TestClient) -> None:
    client.app.dependency_overrides[get_checks] = lambda: {  # type: ignore[attr-defined]
        "database": lambda: None,
        "queue": lambda: None,
    }
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "checks": {"database": "ok", "queue": "ok"}}


def test_not_ready_names_the_failure_without_leaking_details(
    client: TestClient, capsys: pytest.CaptureFixture[str]
) -> None:
    def broken() -> None:
        raise ConnectionError("could not connect with password db-password")

    client.app.dependency_overrides[get_checks] = lambda: {  # type: ignore[attr-defined]
        "database": broken,
        "queue": lambda: None,
    }
    response = client.get("/ready")
    assert response.status_code == 503
    assert response.json() == {
        "status": "unavailable",
        "checks": {"database": "unavailable", "queue": "ok"},
    }
    logs = capsys.readouterr().out
    assert "readiness_check_failed" in logs
    assert "db-password" not in logs + response.text


def test_a_stuck_dependency_does_not_delay_the_answer(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(health, "READY_TIMEOUT_SECONDS", 0.2)
    release = threading.Event()

    def stuck() -> None:
        release.wait(10)

    client.app.dependency_overrides[get_checks] = lambda: {  # type: ignore[attr-defined]
        "database": stuck,
        "queue": lambda: None,
    }
    started = time.monotonic()
    try:
        response = client.get("/ready")
    finally:
        release.set()
    assert time.monotonic() - started < 5
    assert response.json()["checks"] == {"database": "unavailable", "queue": "ok"}


def test_request_logs_are_json_without_the_query_string(
    client: TestClient, capsys: pytest.CaptureFixture[str]
) -> None:
    response = client.get("/health?phone=0240000000", headers={"X-Request-ID": "forged"})
    entry = json.loads(capsys.readouterr().out.splitlines()[-1])
    assert entry["event"] == "request"
    assert entry["path"] == "/health"
    assert entry["request_id"] == response.headers["X-Request-ID"] != "forged"
    assert "0240000000" not in json.dumps(entry)


def test_settings_hide_credentials() -> None:
    settings = Settings(
        database_url=SecretStr("postgresql+psycopg://user:db-password@db/safebuy"),
        redis_url=SecretStr("redis://redis/0"),
    )
    assert "db-password" not in repr(settings)
