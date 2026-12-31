# Architecture

## Overview

```mermaid
flowchart LR
    person["Buyer, vendor or admin"] --> web["Web app<br/>Next.js"]
    web --> api["API<br/>FastAPI"]
    api --> db[("Postgres")]
    api --> queue[("Redis queue")]
    api --> storage[("S3 storage")]
    api --> pay["Payment provider<br/>test mode only"]
    queue --> worker["Worker<br/>photo matching"]
    storage --> worker
    worker --> queue
```

This is the target design. Today the API reaches Postgres and Redis for its readiness check only, and the worker consumes the queue with a stub matcher. Storage and payments are not connected.

- **Web app:** what people see. It calls the API from the server, so the API address and session never reach page scripts.
- **API:** the only part that changes orders or talks to the payment provider. One deployable service, divided into modules ([ADR 0001](adr/0001-modular-monolith.md)).
- **Worker:** slow image work, kept out of web requests. It has no database access: it reads jobs and returns results through the queue.
- **Postgres:** the source of truth. Anything in Redis can be rebuilt from it.
- **Storage:** private images, reached through short-lived signed links ([ADR 0005](adr/0005-media-and-privacy.md)).

## API modules

| Module | Responsible for | Sprint |
|---|---|---|
| `identity` | Accounts, sessions, roles | 2 |
| `vendors` | Profiles, handles, lookup | 2 |
| `reports` | Scam reports and moderation | 3 |
| `snapshots` | Saved listings and their photos | 3 |
| `orders` | SafeBuy links and the order lifecycle | Rules exist; the rest is 4 |
| `payments` | Holding, releasing and refunding | Interface and fake exist; the rest is 5 |
| `disputes` | Delivery photos, evidence, decisions | 6 |

A module may call another module's functions but not query its tables.

## Rules that hold everywhere

1. **Order status changes only through `orders.machine.apply`.** The new status and its `order_events` row are saved in one transaction, with the order row locked.
2. **Money is a whole number of pesewas** plus a currency code. Never a float.
3. **Times are stored with a time zone.** The server's clock decides deadlines.
4. **Payment calls can be repeated safely.** Each hold carries an idempotency key.
5. **A photo match score is advice.** A person decides every dispute.
6. **Logs carry no phone numbers, message text or credentials.**

## The queue

A job stays on a `processing` list until it is finished, so a crash cannot lose it. It may run twice, so handlers must be repeatable. After three failed attempts it moves to a `dead` list.

Crash recovery requeues everything in `processing`, which is only right with **one worker**. Running more needs a lease per job first.

## Open questions

These need an answer before the sprint shown.

| Question | Before sprint |
|---|---|
| How do people sign in: SMS code, WhatsApp code or password? SMS costs money per message. | 2 |
| Who can see a scam report, and how does a vendor reply or appeal? | 3 |
| A payment confirmation can arrive after the order expired. Refund automatically? | 5 |
| A vendor cannot fulfil a paid order. Today the buyer must wait for the deadline to dispute. Add a vendor-initiated refund? | 5 |
| A buyer receives the item but never confirms. Today an admin can confirm for them with a reason. Is that enough? | 6 |
