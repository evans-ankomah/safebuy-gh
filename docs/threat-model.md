# Threat model

What could go wrong, and what the design does about it. "Built" means the code exists today. Everything else is a requirement for the sprint shown.

| Threat | Response | When |
|---|---|---|
| Vendor claims a delivery that never happened, to be paid automatically | Only the buyer, or an admin with a reason, can confirm delivery | Built |
| Someone rewrites an order's history | `order_events` refuses updates and deletes | Built |
| Buyer receives the right item and claims otherwise | Listing snapshot, delivery photos, dispute history, human decision | 6 |
| Vendor edits or deletes the listing after payment | Snapshot is saved before payment and never edited | 3 |
| False or malicious scam reports, which could also be defamatory | Moderation before publishing, right of reply, rate limits | 3 |
| Someone impersonates a real vendor | Handles are confirmed by proving control of the account, not by an uploaded certificate | 2 |
| Forged payment confirmation | Check the webhook signature, then confirm the payment with the provider | 5 |
| Payment confirmation delivered twice | Idempotency key and a unique provider reference | Partly built; 5 |
| Guessing SafeBuy links | At least 128 bits of randomness, rate limits, no personal data on the public page | 4 |
| One user opens another's order | Ownership check on every query, with tests for each endpoint | 4 |
| Sign-in code guessing, or SMS sent to run up cost | Attempt limits, expiry, limits per number and per address | 2 |
| Harmful file uploaded as a photo | Check the real type and size, re-encode, never serve from the app's domain | 3 |
| Photos reveal someone's location | Remove metadata when re-encoding | 3 |
| Pasted links used to reach internal services | The server never fetches a pasted link ([ADR 0004](adr/0004-no-scraping.md)) | 3 |
| An admin abuses their access | Every decision needs a reason and is recorded against their ID | Rules built; 6 |
| Credentials leak through logs or the public repository | URLs are secret types, logs leave out query strings, `.env` is ignored | Built |

Real money, production hosting and a formal security review are out of scope. All three need this document revisited.
