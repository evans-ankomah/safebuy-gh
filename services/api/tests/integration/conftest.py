"""These tests need real services. CI always runs them; locally they skip without the URLs.

The test database is emptied, so its name must end in _test.
"""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic.config import Config
from sqlalchemy import Engine, create_engine, make_url, text

API_ROOT = Path(__file__).parents[2]


def required_env(name: str) -> str:
    value = os.environ.get(name)
    if value is None:
        if os.environ.get("CI"):
            pytest.fail(f"{name} must be set in CI")
        pytest.skip(f"{name} is not set")
    return value


@pytest.fixture
def database_url() -> str:
    url = required_env("SAFEBUY_TEST_DATABASE_URL")
    if not (make_url(url).database or "").endswith("_test"):
        pytest.fail("Refusing to empty a database whose name does not end in _test")
    return url


@pytest.fixture
def redis_url() -> str:
    return required_env("SAFEBUY_TEST_REDIS_URL")


@pytest.fixture
def engine(database_url: str) -> Iterator[Engine]:
    engine = create_engine(database_url)
    with engine.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
    yield engine
    engine.dispose()


@pytest.fixture
def alembic_config(engine: Engine, database_url: str, monkeypatch: pytest.MonkeyPatch) -> Config:
    monkeypatch.setenv("SAFEBUY_DATABASE_URL", database_url)
    return Config(API_ROOT / "alembic.ini")
