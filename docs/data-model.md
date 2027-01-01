# Data model

Defined in [`models.py`](../services/api/src/safebuy_api/models.py) and created by the migrations. A CI test fails if the two disagree.

```mermaid
erDiagram
    users ||--o{ vendors : owns
    vendors ||--o{ vendor_handles : has
    vendors ||--o{ scam_reports : receives
    users ||--o{ scam_reports : writes
    vendors ||--o{ listing_snapshots : promises
    listing_snapshots ||--o{ orders : "is ordered as"
    vendors ||--o{ orders : sells
    users ||--o{ orders : buys
    orders ||--o{ order_events : records
    orders ||--o| payments : "is paid by"
    orders ||--o| deliveries : "arrives as"
    orders ||--o| disputes : "may have"
    disputes ||--o{ dispute_evidence : contains
    listing_snapshots ||--o{ media : shows
    deliveries ||--o{ media : shows
    media ||--o{ dispute_evidence : supports
```

| Table | Purpose |
|---|---|
| `users` | An account. The same person can buy and sell; `role` only separates admins |
| `vendors` | A seller's profile. It can exist before the vendor signs up, with no owner |
| `vendor_handles` | An Instagram, Facebook or WhatsApp identity, unique per platform |
| `scam_reports` | A buyer's report, private until a moderator publishes it |
| `listing_snapshots` | What was promised. A changed listing is a new snapshot |
| `orders` | One purchase and its current status |
| `order_events` | Every status change: who, when and why. A trigger refuses edits and deletes |
| `payments` | The held payment and the provider's reference |
| `deliveries` | Dispatch, delivery and photo match result |
| `media` | An uploaded image. The file itself is in storage |
| `disputes` | One dispute per order, and its outcome |
| `dispute_evidence` | Photos and notes from either side |

## Conventions

- **Amounts** are whole pesewas in `*_minor` columns. GHS 250.00 is `25000`.
- **Statuses** are text with a `CHECK`, so adding one is an ordinary migration.
- **IDs** are random UUIDs. Shareable links use a separate random `public_code`.

`orders.status` is the current state and `order_events` is how it got there. The API writes both in one transaction.

## Personal data

Phone numbers, names, photos and report text are personal data, and `order_events` cannot be deleted. Events therefore refer to people by ID only, and the free-text `reason` should not name anyone. How long to keep each kind of data is still to be decided (backlog F-6).
