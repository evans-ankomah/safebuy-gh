"""Liveness and readiness.

/health says the process is up. /ready says it can reach what it needs to serve requests.
"""

import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Annotated, Literal

import structlog
from fastapi import APIRouter, Depends, Request, Response, status
from pydantic import BaseModel
from redis import Redis
from sqlalchemy import Engine, text

log = structlog.get_logger()
router = APIRouter(tags=["health"])

CheckState = Literal["ok", "unavailable"]
Check = Callable[[], None]

# Callers have their own timeouts, so a stuck dependency must not delay the answer. The web
# app waits longer than this: see getApiStatus.
READY_TIMEOUT_SECONDS = 3.0

# Shared and small, so repeated probes during an outage cannot pile up threads.
_executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="readiness")


class Health(BaseModel):
    status: Literal["ok"] = "ok"


class Readiness(BaseModel):
    status: CheckState
    checks: dict[str, CheckState]


def build_checks(engine: Engine, redis: Redis) -> dict[str, Check]:
    def database() -> None:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

    def queue() -> None:
        redis.ping()

    return {"database": database, "queue": queue}


def get_checks(request: Request) -> dict[str, Check]:
    checks: dict[str, Check] = request.app.state.checks
    return checks


@router.get("/health")
def health() -> Health:
    return Health()


@router.get("/ready", responses={503: {"model": Readiness}})
def ready(
    response: Response, checks: Annotated[dict[str, Check], Depends(get_checks)]
) -> Readiness:
    deadline = time.monotonic() + READY_TIMEOUT_SECONDS
    running = {name: _executor.submit(check) for name, check in checks.items()}

    results: dict[str, CheckState] = {}
    for name, future in running.items():
        try:
            future.result(timeout=max(0.0, deadline - time.monotonic()))
            results[name] = "ok"
        except Exception as error:
            future.cancel()
            # The type is enough to diagnose; the message can contain connection details.
            log.warning("readiness_check_failed", check=name, error_type=type(error).__name__)
            results[name] = "unavailable"

    all_ok = all(state == "ok" for state in results.values())
    if not all_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return Readiness(status="ok" if all_ok else "unavailable", checks=results)
