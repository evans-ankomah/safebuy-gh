from typing import Protocol

from safebuy_worker.contracts import ImageMatchJob, ImageMatchResult


class ImageMatcher(Protocol):
    def match(self, job: ImageMatchJob) -> ImageMatchResult: ...


class StubMatcher:
    """Stands in until the vision model exists. It reports no score rather than a made-up one."""

    def match(self, job: ImageMatchJob) -> ImageMatchResult:
        return ImageMatchResult(delivery_id=job.delivery_id, status="not_evaluated")
