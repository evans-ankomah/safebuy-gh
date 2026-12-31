import uuid

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import Engine, inspect, text
from sqlalchemy.exc import DBAPIError, IntegrityError

from safebuy_api.config import Settings
from safebuy_api.main import create_app
from safebuy_api.models import Base

pytestmark = pytest.mark.integration


def test_migrations_go_up_down_and_up_again(alembic_config: Config, engine: Engine) -> None:
    expected = set(Base.metadata.tables) | {"alembic_version"}

    command.upgrade(alembic_config, "head")
    assert set(inspect(engine).get_table_names()) == expected

    command.downgrade(alembic_config, "base")
    assert set(inspect(engine).get_table_names()) == {"alembic_version"}
    with engine.connect() as connection:
        functions = connection.scalar(
            text("SELECT count(*) FROM pg_proc WHERE proname = 'reject_order_event_change'")
        )
    assert functions == 0

    command.upgrade(alembic_config, "head")
    assert set(inspect(engine).get_table_names()) == expected


def test_models_and_migrations_agree(alembic_config: Config) -> None:
    command.upgrade(alembic_config, "head")
    command.check(alembic_config)


@pytest.fixture
def order_id(alembic_config: Config, engine: Engine) -> uuid.UUID:
    command.upgrade(alembic_config, "head")
    with engine.begin() as connection:
        user = connection.scalar(
            text(
                "INSERT INTO users (phone_e164, display_name)"
                " VALUES ('+233200000000', 'Test user') RETURNING id"
            )
        )
        vendor = connection.scalar(
            text("INSERT INTO vendors (display_name) VALUES ('Test vendor') RETURNING id")
        )
        snapshot = connection.scalar(
            text(
                "INSERT INTO listing_snapshots"
                " (vendor_id, created_by, title, description, price_minor, content_sha256)"
                " VALUES (:vendor, :user, 'Shoes', 'Black, size 42', 25000, repeat('0', 64))"
                " RETURNING id"
            ),
            {"vendor": vendor, "user": user},
        )
        order: uuid.UUID = connection.scalar(
            text(
                "INSERT INTO orders"
                " (public_code, vendor_id, snapshot_id, created_by_role, amount_minor)"
                " VALUES ('test-code', :vendor, :snapshot, 'vendor', 25000) RETURNING id"
            ),
            {"vendor": vendor, "snapshot": snapshot},
        )
        connection.execute(
            text(
                "INSERT INTO order_events"
                " (order_id, action, from_status, to_status, actor_role, occurred_at)"
                " VALUES (:order, 'offer', 'draft', 'offered', 'vendor', now())"
            ),
            {"order": order},
        )
    return order


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE order_events SET reason = 'changed'",
        "DELETE FROM order_events",
        "TRUNCATE order_events",
    ],
)
def test_order_history_cannot_be_changed(
    engine: Engine, order_id: uuid.UUID, statement: str
) -> None:
    with pytest.raises(DBAPIError, match="append-only"), engine.begin() as connection:
        connection.execute(text(statement))
    with engine.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM order_events")) == 1


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE orders SET status = 'made_up'",
        "UPDATE orders SET amount_minor = 0",
        "UPDATE orders SET created_by_role = 'admin'",
    ],
)
def test_invalid_orders_are_refused(engine: Engine, order_id: uuid.UUID, statement: str) -> None:
    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.execute(text(statement))


def test_ready_with_real_services(engine: Engine, database_url: str, redis_url: str) -> None:
    settings = Settings(
        environment="test",
        database_url=SecretStr(database_url),
        redis_url=SecretStr(redis_url),
    )
    with TestClient(create_app(settings)) as client:
        response = client.get("/ready")
    assert response.json() == {"status": "ok", "checks": {"database": "ok", "queue": "ok"}}
