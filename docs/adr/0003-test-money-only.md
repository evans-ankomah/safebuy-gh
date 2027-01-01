# 0003: Test money only

**Status:** Accepted, December 2026

## Context
Holding a buyer's money until delivery is the core of the product, and it is also escrow. In Ghana, payment services are regulated under the Payment Systems and Services Act, 2019 (Act 987) and overseen by the Bank of Ghana. This is a personal project with no licence. This record is not legal advice.

## Decision
Build the whole flow against a payment interface. Use an in-memory fake now and Paystack test mode in sprint 5. Configuration accepts no live provider, and live keys must never be added.

## Consequences
- The full journey can be built and shown without risk to anyone's money.
- Going live needs legal advice and probably a licensed partner. It is a new decision, not a configuration change.
- Paystack's normal split payments settle automatically, so they do not hold money. Sprint 5 has to establish what test mode can really represent.
