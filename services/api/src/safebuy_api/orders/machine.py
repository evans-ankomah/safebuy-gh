"""The order lifecycle: which actions are allowed, by whom, and when.

Pure Python on purpose. Callers load an order, call `apply`, then save the new status and the
returned transition in one database transaction. See docs/order-state-machine.md.
"""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class OrderStatus(StrEnum):
    DRAFT = "draft"
    OFFERED = "offered"
    ACCEPTED = "accepted"
    PAID_HELD = "paid_held"
    DISPATCHED = "dispatched"
    DELIVERED = "delivered"
    DISPUTED = "disputed"
    RELEASED = "released"
    REFUNDED = "refunded"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


TERMINAL_STATUSES = frozenset(
    {OrderStatus.RELEASED, OrderStatus.REFUNDED, OrderStatus.CANCELLED, OrderStatus.EXPIRED}
)


class ActorRole(StrEnum):
    BUYER = "buyer"
    VENDOR = "vendor"
    ADMIN = "admin"
    SYSTEM = "system"


class OrderAction(StrEnum):
    OFFER = "offer"
    ACCEPT = "accept"
    CANCEL = "cancel"
    EXPIRE = "expire"
    HOLD_PAYMENT = "hold_payment"
    DISPATCH = "dispatch"
    CONFIRM_DELIVERY = "confirm_delivery"
    APPROVE = "approve"
    AUTO_RELEASE = "auto_release"
    DISPUTE_NOT_RECEIVED = "dispute_not_received"
    DISPUTE_WRONG_ITEM = "dispute_wrong_item"
    RESOLVE_RELEASE = "resolve_release"
    RESOLVE_REFUND = "resolve_refund"


class OrderError(Exception):
    """An action was refused. The order is unchanged."""


class ActionNotAllowed(OrderError):
    """The action does not apply to the order's current status."""


class ActorNotAllowed(OrderError):
    """This role may not perform the action."""


class ConditionNotMet(OrderError):
    """The status and role are right, but a deadline or required detail is not."""


@dataclass(frozen=True, slots=True)
class OrderState:
    """The parts of an order that decide what may happen next."""

    status: OrderStatus
    created_by: ActorRole
    offer_expires_at: datetime | None = None
    delivery_due_at: datetime | None = None
    inspection_ends_at: datetime | None = None


@dataclass(frozen=True, slots=True)
class Transition:
    """What happened, ready to store as one order_events row."""

    action: OrderAction
    from_status: OrderStatus
    to_status: OrderStatus
    actor: ActorRole
    occurred_at: datetime
    reason: str | None


Guard = Callable[[OrderState, ActorRole, datetime], None]


@dataclass(frozen=True, slots=True)
class Rule:
    sources: frozenset[OrderStatus]
    target: OrderStatus
    actors: frozenset[ActorRole]
    guard: Guard | None = None
    # Roles that must explain themselves, because the action overrides or ends something.
    reason_required_from: frozenset[ActorRole] = frozenset()


def _deadline(value: datetime | None, name: str) -> datetime:
    if value is None:
        raise ConditionNotMet(f"The order has no {name}.")
    return value


def _creator_only(state: OrderState, actor: ActorRole, _: datetime) -> None:
    if actor is not state.created_by:
        raise ActorNotAllowed("Only the person who created the order can offer it.")


def _other_party_before_expiry(state: OrderState, actor: ActorRole, now: datetime) -> None:
    if actor is state.created_by:
        raise ActorNotAllowed("The other party has to accept the offer.")
    if now > _deadline(state.offer_expires_at, "offer expiry"):
        raise ConditionNotMet("The offer has expired.")


def _offer_expired(state: OrderState, _: ActorRole, now: datetime) -> None:
    if now <= _deadline(state.offer_expires_at, "offer expiry"):
        raise ConditionNotMet("The offer has not expired yet.")


def _delivery_overdue(state: OrderState, _: ActorRole, now: datetime) -> None:
    if now <= _deadline(state.delivery_due_at, "delivery deadline"):
        raise ConditionNotMet("The delivery deadline has not passed yet.")


def _inspection_open(state: OrderState, _: ActorRole, now: datetime) -> None:
    if now > _deadline(state.inspection_ends_at, "inspection deadline"):
        raise ConditionNotMet("The inspection window has closed.")


def _inspection_closed(state: OrderState, _: ActorRole, now: datetime) -> None:
    if now <= _deadline(state.inspection_ends_at, "inspection deadline"):
        raise ConditionNotMet("The inspection window is still open.")


_BUYER = frozenset({ActorRole.BUYER})
_VENDOR = frozenset({ActorRole.VENDOR})
_ADMIN = frozenset({ActorRole.ADMIN})
_SYSTEM = frozenset({ActorRole.SYSTEM})
_PARTIES = _BUYER | _VENDOR

RULES: dict[OrderAction, Rule] = {
    OrderAction.OFFER: Rule(
        frozenset({OrderStatus.DRAFT}), OrderStatus.OFFERED, _PARTIES, _creator_only
    ),
    OrderAction.ACCEPT: Rule(
        frozenset({OrderStatus.OFFERED}),
        OrderStatus.ACCEPTED,
        _PARTIES,
        _other_party_before_expiry,
    ),
    OrderAction.CANCEL: Rule(
        frozenset({OrderStatus.DRAFT, OrderStatus.OFFERED, OrderStatus.ACCEPTED}),
        OrderStatus.CANCELLED,
        _PARTIES,
    ),
    OrderAction.EXPIRE: Rule(
        frozenset({OrderStatus.OFFERED, OrderStatus.ACCEPTED}),
        OrderStatus.EXPIRED,
        _SYSTEM,
        _offer_expired,
    ),
    OrderAction.HOLD_PAYMENT: Rule(
        frozenset({OrderStatus.ACCEPTED}), OrderStatus.PAID_HELD, _SYSTEM
    ),
    OrderAction.DISPATCH: Rule(frozenset({OrderStatus.PAID_HELD}), OrderStatus.DISPATCHED, _VENDOR),
    # Never the vendor: confirming delivery starts the countdown to automatic release, so a
    # dishonest vendor could otherwise be paid for something that never arrived.
    OrderAction.CONFIRM_DELIVERY: Rule(
        frozenset({OrderStatus.DISPATCHED}),
        OrderStatus.DELIVERED,
        _BUYER | _ADMIN,
        reason_required_from=_ADMIN,
    ),
    OrderAction.APPROVE: Rule(frozenset({OrderStatus.DELIVERED}), OrderStatus.RELEASED, _BUYER),
    OrderAction.AUTO_RELEASE: Rule(
        frozenset({OrderStatus.DELIVERED}), OrderStatus.RELEASED, _SYSTEM, _inspection_closed
    ),
    OrderAction.DISPUTE_NOT_RECEIVED: Rule(
        frozenset({OrderStatus.PAID_HELD, OrderStatus.DISPATCHED}),
        OrderStatus.DISPUTED,
        _BUYER,
        _delivery_overdue,
    ),
    OrderAction.DISPUTE_WRONG_ITEM: Rule(
        frozenset({OrderStatus.DELIVERED}),
        OrderStatus.DISPUTED,
        _BUYER,
        _inspection_open,
        reason_required_from=_BUYER,
    ),
    OrderAction.RESOLVE_RELEASE: Rule(
        frozenset({OrderStatus.DISPUTED}),
        OrderStatus.RELEASED,
        _ADMIN,
        reason_required_from=_ADMIN,
    ),
    OrderAction.RESOLVE_REFUND: Rule(
        frozenset({OrderStatus.DISPUTED}),
        OrderStatus.REFUNDED,
        _ADMIN,
        reason_required_from=_ADMIN,
    ),
}


def apply(
    state: OrderState,
    action: OrderAction,
    actor: ActorRole,
    now: datetime,
    reason: str | None = None,
) -> Transition:
    """Return the transition for this action, or raise an OrderError."""
    if now.tzinfo is None:
        raise ValueError("now must include a time zone")

    rule = RULES[action]
    if state.status not in rule.sources:
        raise ActionNotAllowed(f"Cannot {action} an order that is {state.status}.")
    if actor not in rule.actors:
        raise ActorNotAllowed(f"A {actor} cannot {action} an order.")
    if rule.guard is not None:
        rule.guard(state, actor, now)

    reason = reason.strip() if reason else None
    if actor in rule.reason_required_from and not reason:
        raise ConditionNotMet(f"A reason is required to {action}.")

    return Transition(action, state.status, rule.target, actor, now, reason or None)
