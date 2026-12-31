from datetime import UTC, datetime, timedelta
from itertools import product

import pytest

from safebuy_api.orders.machine import (
    RULES,
    TERMINAL_STATUSES,
    ActionNotAllowed,
    ActorNotAllowed,
    ConditionNotMet,
    OrderState,
    apply,
)
from safebuy_api.orders.machine import ActorRole as R
from safebuy_api.orders.machine import OrderAction as A
from safebuy_api.orders.machine import OrderStatus as S

NOW = datetime(2027, 1, 4, 12, tzinfo=UTC)
PAST = NOW - timedelta(hours=1)
FUTURE = NOW + timedelta(hours=1)

# Written out by hand, separately from RULES, so a wrong rule cannot agree with itself.
# (from, action, role) -> to. The vendor created every order in this table.
ALLOWED = {
    (S.DRAFT, A.OFFER, R.VENDOR): S.OFFERED,
    (S.OFFERED, A.ACCEPT, R.BUYER): S.ACCEPTED,
    (S.DRAFT, A.CANCEL, R.BUYER): S.CANCELLED,
    (S.DRAFT, A.CANCEL, R.VENDOR): S.CANCELLED,
    (S.OFFERED, A.CANCEL, R.BUYER): S.CANCELLED,
    (S.OFFERED, A.CANCEL, R.VENDOR): S.CANCELLED,
    (S.ACCEPTED, A.CANCEL, R.BUYER): S.CANCELLED,
    (S.ACCEPTED, A.CANCEL, R.VENDOR): S.CANCELLED,
    (S.OFFERED, A.EXPIRE, R.SYSTEM): S.EXPIRED,
    (S.ACCEPTED, A.EXPIRE, R.SYSTEM): S.EXPIRED,
    (S.ACCEPTED, A.HOLD_PAYMENT, R.SYSTEM): S.PAID_HELD,
    (S.PAID_HELD, A.DISPATCH, R.VENDOR): S.DISPATCHED,
    (S.DISPATCHED, A.CONFIRM_DELIVERY, R.BUYER): S.DELIVERED,
    (S.DISPATCHED, A.CONFIRM_DELIVERY, R.ADMIN): S.DELIVERED,
    (S.DELIVERED, A.APPROVE, R.BUYER): S.RELEASED,
    (S.DELIVERED, A.AUTO_RELEASE, R.SYSTEM): S.RELEASED,
    (S.PAID_HELD, A.DISPUTE_NOT_RECEIVED, R.BUYER): S.DISPUTED,
    (S.DISPATCHED, A.DISPUTE_NOT_RECEIVED, R.BUYER): S.DISPUTED,
    (S.DELIVERED, A.DISPUTE_WRONG_ITEM, R.BUYER): S.DISPUTED,
    (S.DISPUTED, A.RESOLVE_RELEASE, R.ADMIN): S.RELEASED,
    (S.DISPUTED, A.RESOLVE_REFUND, R.ADMIN): S.REFUNDED,
}


def state_where_deadlines_allow(status: S, action: A, created_by: R = R.VENDOR) -> OrderState:
    """An order whose deadlines are right for the action, so only status and role decide."""
    return OrderState(
        status=status,
        created_by=created_by,
        offer_expires_at=PAST if action is A.EXPIRE else FUTURE,
        delivery_due_at=PAST,
        inspection_ends_at=PAST if action is A.AUTO_RELEASE else FUTURE,
    )


@pytest.mark.parametrize(("status", "action", "actor"), list(product(S, A, R)))
def test_every_combination_of_status_action_and_role(status: S, action: A, actor: R) -> None:
    state = state_where_deadlines_allow(status, action)
    expected = ALLOWED.get((status, action, actor))

    if expected is None:
        with pytest.raises((ActionNotAllowed, ActorNotAllowed)):
            apply(state, action, actor, NOW, reason="because")
        return

    transition = apply(state, action, actor, NOW, reason="because")
    assert transition.from_status is status
    assert transition.to_status is expected
    assert transition.action is action
    assert transition.actor is actor
    assert transition.occurred_at == NOW
    assert transition.reason == "because"


def test_every_action_has_a_rule_and_finished_orders_have_none() -> None:
    assert set(RULES) == set(A)
    assert not any(rule.sources & TERMINAL_STATUSES for rule in RULES.values())


@pytest.mark.parametrize(("creator", "other"), [(R.BUYER, R.VENDOR), (R.VENDOR, R.BUYER)])
def test_one_party_offers_and_the_other_accepts(creator: R, other: R) -> None:
    draft = state_where_deadlines_allow(S.DRAFT, A.OFFER, creator)
    offered = state_where_deadlines_allow(S.OFFERED, A.ACCEPT, creator)

    assert apply(draft, A.OFFER, creator, NOW).to_status is S.OFFERED
    assert apply(offered, A.ACCEPT, other, NOW).to_status is S.ACCEPTED
    with pytest.raises(ActorNotAllowed):
        apply(draft, A.OFFER, other, NOW)
    with pytest.raises(ActorNotAllowed):
        apply(offered, A.ACCEPT, creator, NOW)


# (status, action, role, deadline field, is the action allowed at the exact deadline?)
DEADLINES = [
    (S.OFFERED, A.ACCEPT, R.BUYER, "offer_expires_at", True),
    (S.OFFERED, A.EXPIRE, R.SYSTEM, "offer_expires_at", False),
    (S.PAID_HELD, A.DISPUTE_NOT_RECEIVED, R.BUYER, "delivery_due_at", False),
    (S.DISPATCHED, A.DISPUTE_NOT_RECEIVED, R.BUYER, "delivery_due_at", False),
    (S.DELIVERED, A.DISPUTE_WRONG_ITEM, R.BUYER, "inspection_ends_at", True),
    (S.DELIVERED, A.AUTO_RELEASE, R.SYSTEM, "inspection_ends_at", False),
]


@pytest.mark.parametrize(("status", "action", "actor", "field", "allowed_until"), DEADLINES)
def test_deadlines(status: S, action: A, actor: R, field: str, allowed_until: bool) -> None:
    def attempt(deadline: datetime | None) -> None:
        state = OrderState(status=status, created_by=R.VENDOR, **{field: deadline})
        apply(state, action, actor, NOW, reason="because")

    just_after = NOW - timedelta(microseconds=1)
    if allowed_until:
        attempt(NOW)
        with pytest.raises(ConditionNotMet):
            attempt(just_after)
    else:
        attempt(just_after)
        with pytest.raises(ConditionNotMet):
            attempt(NOW)

    with pytest.raises(ConditionNotMet):
        attempt(None)


@pytest.mark.parametrize("reason", [None, "", "   "])
@pytest.mark.parametrize(
    ("status", "action", "actor"),
    [
        (S.DISPATCHED, A.CONFIRM_DELIVERY, R.ADMIN),
        (S.DELIVERED, A.DISPUTE_WRONG_ITEM, R.BUYER),
        (S.DISPUTED, A.RESOLVE_RELEASE, R.ADMIN),
        (S.DISPUTED, A.RESOLVE_REFUND, R.ADMIN),
    ],
)
def test_a_reason_is_required(status: S, action: A, actor: R, reason: str | None) -> None:
    with pytest.raises(ConditionNotMet):
        apply(state_where_deadlines_allow(status, action), action, actor, NOW, reason)


def test_a_buyer_confirms_delivery_without_a_reason() -> None:
    state = state_where_deadlines_allow(S.DISPATCHED, A.CONFIRM_DELIVERY)
    assert apply(state, A.CONFIRM_DELIVERY, R.BUYER, NOW).reason is None


def test_times_without_a_zone_are_rejected() -> None:
    state = state_where_deadlines_allow(S.DRAFT, A.OFFER)
    with pytest.raises(ValueError, match="time zone"):
        apply(state, A.OFFER, R.VENDOR, NOW.replace(tzinfo=None))
