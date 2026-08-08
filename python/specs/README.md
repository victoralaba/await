# Python Backend — Spec-First Development

This folder holds the design docs that drive the **Python/FastAPI** backend rewrite. Agents read these to understand what to build and track progress. Docs live centrally in `python/docs/`; specs are the working designs.

## How It Works

1. **Before implementing a feature**, create a spec folder with design docs (copy the template)
2. **Read the design** before writing any code
3. **Track progress** in `implementation.md`
4. **Record decisions** in `decisions.md` (ADRs)
5. **Ship the doc** to `python/docs/` and, when finalized, copy it into each owning domain

## Standard stack

- FastAPI, **SQLAlchemy 2.x** ORM, Alembic migrations, Pydantic v2 contracts.
- Domain-first layout under `python/domain/{domain}/` (see `python/docs/AGENTS.md`).

## Starting a New Feature

```bash
cp -r python/specs/_templates python/specs/{feature-name}
```

Then tell the agent:
```
"I want to build {feature}. Here's my idea: [description].
Review the codebase and fill in python/specs/{feature}/design.md"
```

## File Structure

| File/Folder | Purpose |
|-------------|---------|
| `CLAUDE.md`      | Instructions for the agent on this feature |
| `design.md`      | Source of truth — what to build and how |
| `implementation.md` | Progress — done, in progress, blocked |
| `decisions.md`   | ADRs — why decisions were made |
| `prompts.md`     | Reusable prompts |
| `future-work.md` | Deferred ideas |
| `docs/`          | The feature's reference doc (copied to the domain when finalized) |

## Dependency Discipline

- Every dependency (PyPI package, ORM/driver, storage/queue/cache) is recorded in the spec's `## Dependencies` and in `python/docs/`.
- ORM is pinned to **SQLAlchemy 2.x** — do not introduce a second ORM.
- **When you add or change a dependency, update the spec and the dependency docs.** This is mandatory.

## Session Continuity

On a new session, say "Continue working on {feature}" — the agent reads `implementation.md` to pick up where it left off.

## Respecting the Python Scope

- Backend only. The Next.js web frontend stays TypeScript at the repo root and is **out of scope** for specs here (only its consumed contract may be listed).
- Reference the TS origin (`packages/features/`, `apps/api/v2`, `packages/prisma/schema.prisma`) for **capabilities**, not for a versioning scheme to reproduce.
- Fresh single contract; no `v1`/`v2` shims, no date-stamped resource folders.

## The Most Important Rule

Every PR must be reviewable in under 10 minutes:

- Max 5–7 files changed (excluding tests)
- Max 500 lines changed
- One focused change per PR

If the change is bigger, split it into multiple PRs.