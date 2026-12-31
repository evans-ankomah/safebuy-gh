"""Messages between the API and the worker. Change both sides together."""

from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ImageMatchJob(BaseModel):
    """Compare delivery photos with the listing photos the buyer was promised."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    delivery_id: UUID
    listing_keys: Annotated[tuple[str, ...], Field(min_length=1)]
    delivery_keys: Annotated[tuple[str, ...], Field(min_length=1)]


class ImageMatchResult(BaseModel):
    """The score is advice for a person deciding a dispute. It never moves money by itself."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    delivery_id: UUID
    status: Literal["completed", "not_evaluated", "failed"]
    score: Annotated[float, Field(ge=0, le=1)] | None = None
