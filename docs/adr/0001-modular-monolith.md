# 0001: One API divided into modules

**Status:** Accepted, December 2026

## Context
One person is building and running this. Orders, payments and disputes must change together, or money and status can disagree.

## Decision
Build one API service with clear internal modules, and one separate worker for image work. The worker is separate because its load and its libraries are very different.

## Consequences
- An order, its event and its payment record can be saved in one database transaction.
- There is one API to deploy, log and debug.
- Nothing physically stops one module reading another's tables. Reviews have to catch it.
- A module can become its own service later if it needs to scale alone.
