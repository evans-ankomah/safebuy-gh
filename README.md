# SafeBuy GH

Buyer protection for people in Ghana who order from Instagram, Facebook and WhatsApp vendors.

Buying from a social media vendor goes wrong in two ways:

- **Wrong item:** what arrives does not match what was shown.
- **No item:** the buyer pays and the vendor disappears.

SafeBuy GH will let a buyer check a vendor, save a copy of what was promised, and have payment held until they have received and checked the item.

> **Status: foundation only.** The services start and are tested, and the order rules are written. No product feature works yet. It handles test money only, and must not take real payments: see [ADR 0003](docs/adr/0003-test-money-only.md).

## What is here

| Path | Contents |
|---|---|
| `apps/web` | Next.js web app: landing page and status page |
| `services/api` | FastAPI service: health checks, order state machine, database schema |
| `services/worker` | Queue worker for comparing photos. The matcher is a stub that returns no score |
| `infra/terraform` | AWS layout, validated but never applied |
| `docs` | Architecture, decisions, data model, backlog |

Start with [the architecture](docs/architecture.md) and [the order state machine](docs/order-state-machine.md).

## Open it in VS Code

Open this folder in VS Code and accept the recommended extensions. Then, from **Terminal > Run Task**:

1. **Install dependencies**, once.
2. Create the env files, once: copy `.env.example` to `.env` in `services/api` and `services/worker`, and to `.env.local` in `apps/web`. Git ignores the copies, so put any real key there and never in an example file.

In **Run and Debug**, choose **SafeBuy (everything)** and press F5. It starts the containers, updates the database, then runs the API, worker and web app with breakpoints working.

The **Check everything** task runs every check that GitHub Actions does.

## Run it from a terminal

You need [Docker](https://docs.docker.com/get-docker/), [uv](https://docs.astral.sh/uv/) and Node.js 22.18 or later.

Start Postgres, Redis and storage from the repository root. Postgres is on port 55432 and Redis on 56379, so they do not clash with copies already installed:

```
docker compose up --detach --wait
```

In `services/api`, copy `.env.example` to `.env`. Alembic reads the database URL from the environment, so load the file for it:

```
uv run --env-file .env alembic upgrade head
uv run uvicorn --factory safebuy_api.main:create_app --port 8000
```

In `services/worker`, copy `.env.example` to `.env`:

```
uv run safebuy-worker
```

In `apps/web`, copy `.env.example` to `.env.local`:

```
npm ci
npm run dev
```

Open http://localhost:3000/status. The API, database and job queue should all say "Working". The API's own reference is at http://localhost:8000/docs.

## Check your changes

| Where | Commands |
|---|---|
| `services/api`, `services/worker` | `uv run ruff format --check .`, `uv run ruff check .`, `uv run mypy`, `uv run pytest` |
| `apps/web` | `npm run lint`, `npm run typecheck`, `npm test`, `npm run build` |
| `infra/terraform` | `terraform fmt -check -recursive`, `terraform validate` |

Tests that need real Postgres or Redis skip unless you set `SAFEBUY_TEST_DATABASE_URL` and `SAFEBUY_TEST_REDIS_URL`. The database is emptied, so its name must end in `_test`. The **Check everything** task in VS Code sets both, and CI always runs them.

GitHub Actions is optional for now and does not have to pass before merging. Run **Check everything** before you merge instead.
