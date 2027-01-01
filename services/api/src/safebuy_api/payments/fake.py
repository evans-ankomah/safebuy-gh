from dataclasses import replace

from safebuy_api.payments.provider import Payment, PaymentError, PaymentStatus


class FakePaymentProvider:
    """In-memory provider for development and tests. No money moves."""

    def __init__(self) -> None:
        self._payments: dict[str, Payment] = {}

    def hold(self, *, idempotency_key: str, amount_minor: int, currency: str) -> Payment:
        if amount_minor <= 0:
            raise PaymentError("The amount must be more than zero.")
        reference = f"fake_{idempotency_key}"
        existing = self._payments.get(reference)
        if existing is not None:
            if (existing.amount_minor, existing.currency) != (amount_minor, currency):
                raise PaymentError("This key was already used for a different payment.")
            return existing
        payment = Payment(reference, amount_minor, currency, PaymentStatus.HELD)
        self._payments[reference] = payment
        return payment

    def release(self, reference: str) -> Payment:
        return self._settle(reference, PaymentStatus.RELEASED)

    def refund(self, reference: str) -> Payment:
        return self._settle(reference, PaymentStatus.REFUNDED)

    def _settle(self, reference: str, target: PaymentStatus) -> Payment:
        payment = self._payments.get(reference)
        if payment is None:
            raise PaymentError("Unknown payment.")
        if payment.status is target:
            return payment
        if payment.status is not PaymentStatus.HELD:
            raise PaymentError(f"A {payment.status} payment cannot become {target}.")
        settled = replace(payment, status=target)
        self._payments[reference] = settled
        return settled
