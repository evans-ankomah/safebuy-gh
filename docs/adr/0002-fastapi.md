# 0002: FastAPI for the API

**Status:** Accepted, December 2026

## Context
The choice was between FastAPI and NestJS. Photo matching needs Python either way.

## Decision
Use FastAPI with SQLAlchemy and Alembic. The web app stays in TypeScript with Next.js.

## Consequences
- The API and worker share one language, one set of tools and one style of data validation.
- The web app cannot import the API's types. Generate them from the OpenAPI description once real endpoints exist.
