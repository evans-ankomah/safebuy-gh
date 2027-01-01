import pytest

from safebuy_api.payments.fake import FakePaymentProvider
from safebuy_api.payments.provider import Payment, PaymentError, PaymentStatus


@pytest.fixture
def provider() -> FakePaymentProvider:
    return FakePaymentProvider()


@pytest.fixture
def held(provider: FakePaymentProvider) -> Payment:
    return provider.hold(idempotency_key="order-1", amount_minor=25_000, currency="GHS")


def test_repeating_a_hold_does_not_charge_twice(
    provider: FakePaymentProvider, held: Payment
) -> None:
    assert held.status is PaymentStatus.HELD
    again = provider.hold(idempotency_key="order-1", amount_minor=25_000, currency="GHS")
    assert again == held


def test_a_key_cannot_be_reused_for_another_amount(
    provider: FakePaymentProvider, held: Payment
) -> None:
    with pytest.raises(PaymentError):
        provider.hold(idempotency_key="order-1", amount_minor=1, currency="GHS")


def test_released_money_cannot_be_refunded(provider: FakePaymentProvider, held: Payment) -> None:
    assert provider.release(held.reference).status is PaymentStatus.RELEASED
    assert provider.release(held.reference).status is PaymentStatus.RELEASED
    with pytest.raises(PaymentError):
        provider.refund(held.reference)


def test_refunded_money_cannot_be_released(provider: FakePaymentProvider, held: Payment) -> None:
    assert provider.refund(held.reference).status is PaymentStatus.REFUNDED
    with pytest.raises(PaymentError):
        provider.release(held.reference)


@pytest.mark.parametrize("amount", [0, -1])
def test_amounts_must_be_positive(provider: FakePaymentProvider, amount: int) -> None:
    with pytest.raises(PaymentError):
        provider.hold(idempotency_key="order-2", amount_minor=amount, currency="GHS")


def test_unknown_payments_are_refused(provider: FakePaymentProvider) -> None:
    with pytest.raises(PaymentError):
        provider.release("fake_missing")
