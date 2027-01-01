"""A small at-least-once queue on Redis lists.

A job moves to `processing` when taken and leaves it only when finished, so a crash cannot lose
it. A job can therefore run twice, and handlers must give the same result both times. Recovery
assumes one worker process: see docs/architecture.md before running more.
"""

import json
from dataclasses import dataclass

from redis import Redis

MAX_ATTEMPTS = 3


@dataclass(frozen=True, slots=True)
class Message:
    raw: bytes
    body: str
    attempt: int


class JobQueue:
    def __init__(self, redis: Redis, name: str) -> None:
        self._redis = redis
        self.waiting = f"safebuy:{name}:waiting"
        self.processing = f"safebuy:{name}:processing"
        self.dead = f"safebuy:{name}:dead"
        self.results = f"safebuy:{name}:results"

    @staticmethod
    def _encode(body: str, attempt: int) -> bytes:
        return json.dumps({"attempt": attempt, "body": body}).encode()

    def put(self, body: str) -> None:
        self._redis.lpush(self.waiting, self._encode(body, attempt=1))

    def recover(self) -> int:
        """Requeue jobs left over from a crash. Call once, before taking any job."""
        count = 0
        while self._redis.lmove(self.processing, self.waiting, "LEFT", "RIGHT") is not None:
            count += 1
        return count

    def take(self, timeout_seconds: int) -> Message | None:
        raw = self._redis.blmove(
            self.waiting, self.processing, timeout_seconds, src="RIGHT", dest="LEFT"
        )
        if raw is None:
            return None
        if not isinstance(raw, bytes):
            raise TypeError("The Redis client must not decode responses.")
        try:
            envelope = json.loads(raw)
            return Message(raw, str(envelope["body"]), int(envelope["attempt"]))
        except (ValueError, KeyError, TypeError):
            # Unreadable, so retrying cannot help. Keep it for a person to look at.
            self._finish(raw, self.dead, raw)
            return None

    def complete(self, message: Message, result: str) -> None:
        self._finish(message.raw, self.results, result.encode())

    def fail(self, message: Message) -> bool:
        """Retry the job, or set it aside after the last attempt. Returns True if retried."""
        if message.attempt >= MAX_ATTEMPTS:
            self._finish(message.raw, self.dead, message.raw)
            return False
        self._finish(message.raw, self.waiting, self._encode(message.body, message.attempt + 1))
        return True

    def _finish(self, raw: bytes, destination: str, value: bytes) -> None:
        with self._redis.pipeline(transaction=True) as pipeline:
            pipeline.lrem(self.processing, 1, raw)  # type: ignore[arg-type]
            pipeline.lpush(destination, value)
            pipeline.execute()
