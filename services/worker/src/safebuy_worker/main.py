import logging
import signal
import threading
from types import FrameType
from typing import Literal

import structlog
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from redis import Redis

from safebuy_worker.contracts import ImageMatchJob
from safebuy_worker.matcher import ImageMatcher, StubMatcher
from safebuy_worker.queue import JobQueue

log = structlog.get_logger()

POLL_SECONDS = 2


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SAFEBUY_", env_file=".env", extra="ignore")

    redis_url: SecretStr
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"


def process_one(queue: JobQueue, matcher: ImageMatcher, timeout_seconds: int) -> bool:
    """Handle at most one job. Returns False when there was nothing to do."""
    message = queue.take(timeout_seconds)
    if message is None:
        return False
    try:
        job = ImageMatchJob.model_validate_json(message.body)
        result = matcher.match(job)
    except Exception as error:
        retried = queue.fail(message)
        log.warning(
            "job_failed",
            attempt=message.attempt,
            retried=retried,
            error_type=type(error).__name__,
        )
        return True
    queue.complete(message, result.model_dump_json())
    log.info("job_completed", delivery_id=str(job.delivery_id), status=result.status)
    return True


def main() -> None:
    settings = Settings()  # type: ignore[call-arg]  # values come from the environment
    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            logging.getLevelNamesMapping()[settings.log_level]
        ),
    )

    stopping = threading.Event()

    def stop(_signal: int, _frame: FrameType | None) -> None:
        stopping.set()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    # The socket timeout must outlast the blocking wait, or an idle queue looks like an outage.
    redis = Redis.from_url(
        settings.redis_url.get_secret_value(),
        socket_connect_timeout=3,
        socket_timeout=POLL_SECONDS + 5,
    )
    queue = JobQueue(redis, "image-match")
    matcher = StubMatcher()

    log.info("worker_started", recovered_jobs=queue.recover())
    while not stopping.is_set():
        process_one(queue, matcher, POLL_SECONDS)
    redis.close()
    log.info("worker_stopped")


if __name__ == "__main__":
    main()
