from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol


class PaymentStatus(StrEnum):
    PENDING = "pending"
    HELD = "held"
    RELEASED = "released"
    REFUNDED = "refunded"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class Payment:
    reference: str
    amount_minor: int  # pesewas
    currency: str
    status: PaymentStatus


class PaymentError(Exception):
    """The provider refused or could not complete the request."""


class PaymentProvider(Protocol):
    """What orders need from a payment service. Repeating any call must be safe."""

    def hold(self, *, idempotency_key: str, amount_minor: int, currency: str) -> Payment: ...

    def release(self, reference: str) -> Payment: ...

    def refund(self, reference: str) -> Payment: ...
