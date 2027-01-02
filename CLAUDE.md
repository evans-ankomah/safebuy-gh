# SafeBuy GH

Buyer protection for people in Ghana who order from social media vendors. Start with `README.md` and `docs/architecture.md`.

## Tickets

Tickets are named `SAF-` and a number, and are in `docs/backlog.md`. Read the whole ticket first. Do that ticket only, and mention anything else you notice instead of fixing it.

## Rules

- Follow the decisions in `docs/adr` and the "Rules that hold everywhere" in `docs/architecture.md`. If a ticket conflicts with them, say so.
- Test money only. Never use live keys, and never put secrets in code, logs or images.
- Use plain English on every page, and design for a phone first.
- Update the docs when behaviour changes.

## This machine is shared

Other work runs here at the same time.

- Use free ports for anything you start.
- Postgres is on port 55432. Create your own database with a random name ending in `_test`. Leave `safebuy` and `safebuy_test` alone, and use your own Redis database number.
- Do not stop, reset or rebuild the `safebuy-gh` containers. To test Docker work, use your own Compose project name, image tags, volumes and ports.
- If an env file is missing, create it from the `.env.example` beside it.
- Stop and remove whatever you started.

## Finishing

Run the checks in the README for what you changed. Then say what you built, what you tested and what you did not. Leave changes uncommitted, and push nothing, unless asked.
