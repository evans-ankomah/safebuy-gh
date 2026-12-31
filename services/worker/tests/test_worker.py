import json
import os
import uuid
from collections.abc import Iterator

import pytest
from fakeredis import FakeRedis
from pydantic import ValidationError
from redis import Redis

from safebuy_worker.contracts import ImageMatchJob, ImageMatchResult
from safebuy_worker.main import process_one
from safebuy_worker.matcher import StubMatcher
from safebuy_worker.queue import MAX_ATTEMPTS, JobQueue


@pytest.fixture(params=["fake", "real"])
def redis(request: pytest.FixtureRequest) -> Iterator[Redis]:
    if request.param == "fake":
        yield FakeRedis()
        return
    url = os.environ.get("SAFEBUY_TEST_REDIS_URL")
    if url is None:
        if os.environ.get("CI"):
            pytest.fail("SAFEBUY_TEST_REDIS_URL must be set in CI")
        pytest.skip("SAFEBUY_TEST_REDIS_URL is not set")
    client = Redis.from_url(url)
    yield client
    client.close()


@pytest.fixture
def queue(redis: Redis) -> Iterator[JobQueue]:
    queue = JobQueue(redis, f"test-{uuid.uuid4()}")
    yield queue
    redis.delete(queue.waiting, queue.processing, queue.dead, queue.results)


def job() -> ImageMatchJob:
    return ImageMatchJob(
        delivery_id=uuid.uuid4(), listing_keys=("listing/a.jpg",), delivery_keys=("delivery/a.jpg",)
    )


class BrokenMatcher:
    def match(self, job: ImageMatchJob) -> ImageMatchResult:
        raise RuntimeError("model crashed")


def test_the_stub_reports_no_score(redis: Redis, queue: JobQueue) -> None:
    wanted = job()
    queue.put(wanted.model_dump_json())

    assert process_one(queue, StubMatcher(), 1)

    raw = redis.lpop(queue.results)
    assert isinstance(raw, bytes)
    result = ImageMatchResult.model_validate_json(raw)
    assert result == ImageMatchResult(delivery_id=wanted.delivery_id, status="not_evaluated")
    assert redis.llen(queue.processing) == redis.llen(queue.waiting) == 0


def test_a_failing_job_is_retried_then_set_aside(redis: Redis, queue: JobQueue) -> None:
    queue.put(job().model_dump_json())

    for attempt in range(1, MAX_ATTEMPTS + 1):
        assert redis.llen(queue.dead) == 0, f"gave up before attempt {attempt}"
        assert process_one(queue, BrokenMatcher(), 1)

    assert redis.llen(queue.dead) == 1
    assert redis.llen(queue.waiting) == redis.llen(queue.processing) == 0


@pytest.mark.parametrize("raw", [b"not json", b"[]", b"{}"])
def test_an_unreadable_message_does_not_stop_the_worker(
    redis: Redis, queue: JobQueue, raw: bytes
) -> None:
    redis.lpush(queue.waiting, raw)
    assert not process_one(queue, StubMatcher(), 1)
    assert redis.lrange(queue.dead, 0, -1) == [raw]
    assert redis.llen(queue.processing) == 0


def test_a_job_survives_a_crash(redis: Redis, queue: JobQueue) -> None:
    queue.put(json.dumps("first"))
    queue.put(json.dumps("second"))
    assert queue.take(1) is not None  # the worker dies here, without finishing

    assert queue.recover() == 1

    recovered = queue.take(1)
    assert recovered is not None
    assert recovered.body == json.dumps("first")


def test_jobs_need_photos_from_both_sides() -> None:
    with pytest.raises(ValidationError):
        ImageMatchJob(delivery_id=uuid.uuid4(), listing_keys=(), delivery_keys=("a.jpg",))
