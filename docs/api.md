# API outline

`/health` and `/ready` exist. The rest is planned, and each sprint settles the details of its own endpoints. The running API publishes its exact reference at `/docs`.

| Endpoint | Who | Sprint |
|---|---|---|
| `GET /health` | Anyone | Done |
| `GET /ready` | Anyone | Done |
| `POST /v1/sessions` | Anyone | 2 |
| `GET /v1/me` | Signed in | 2 |
| `GET /v1/vendors?platform=&handle=` | Anyone, rate limited | 2 |
| `POST /v1/vendors/{id}/claims` | Signed in | 2 |
| `POST /v1/reports` | Signed in | 3 |
| `POST /v1/admin/reports/{id}/decision` | Admin | 3 |
| `POST /v1/uploads` | Signed in | 3 |
| `POST /v1/snapshots` | Signed in | 3 |
| `POST /v1/orders` | Signed in | 4 |
| `GET /v1/links/{public_code}` | Anyone with the link | 4 |
| `POST /v1/orders/{id}/actions/{action}` | Depends on the action | 4 |
| `POST /v1/orders/{id}/payment` | Buyer | 5 |
| `POST /v1/webhooks/paystack` | Paystack, signature checked | 5 |
| `POST /v1/orders/{id}/evidence` | Buyer or vendor | 6 |
| `GET /v1/admin/disputes` | Admin | 6 |

## Conventions

- **Errors** use `application/problem+json` with a stable `type` that the web app can act on.
- **Refused order actions** return `409` for the wrong status or a missed deadline, and `403` for the wrong role.
- **Orders that are not yours** return `404`, so nobody can test which IDs exist.
- **Requests that create something** accept an `Idempotency-Key`, because mobile connections drop.
- **Lists** use cursors rather than page numbers.
