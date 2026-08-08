# Spec-Driven Development Workflow (Python Backend)

This workflow is **opt-in**. Use it when explicitly requested ("use spec-driven development" / "follow the spec workflow").

The Python backend is a **fresh, domain-first build** (see `python/AGENTS.md`). Specs live in `python/specs/`, docs in `python/docs/`.

## Design Documents

Each spec follows this structure:

```
python/specs/{feature}/
├── CLAUDE.md          # Feature-specific instructions (read this first)
├── design.md          # The specification (source of truth)
├── implementation.md  # Current status and what's done
├── decisions.md       # ADR-### — why decisions were made
├── prompts.md         # Reusable prompts
├── future-work.md     # What's deferred
└── docs/              # The feature's reference doc (promoted to the domain on finalization)
```

## Standard stack

- **Web/API:** FastAPI; contracts in **Pydantic v2**; one contract, two transports (HTTP + internal service/MCP).
- **ORM:** **SQLAlchemy 2.x** only. Do not introduce a second ORM.
- **Migrations:** Alembic (autogenerate preferred); no hand-written SQL unless data backfill/hotfix.
- **Layout:** each domain owns its code under `python/domain/{domain}/`; cross-domain reads go through the owning domain's service or read model.

## Dependency discipline — REQUIRED

Dependencies must be *visible and tracked*, never silent:

1. When a feature adds/upgrades a dependency (PyPI package, ORM/async driver, storage, queue, cache), record it in that spec's `## Dependencies` and in `python/docs/`.
2. Keep the ORM pinned to **SQLAlchemy 2.x**; do not introduce a parallel ORM.
3. Dependency-affecting decisions get an ADR in `decisions.md`.
4. Update the repo-level dependency docs (`python/AGENTS.md`, `python/docs/`) so agent + human readers stay current.

## Creating a New Spec

1. Copy the template: `cp -r python/specs/_templates python/specs/{feature-name}`
2. Read `python/docs/AGENTS.md` (index/conventions) and the owning domain's `python/domain/{domain}/AGENTS.md`.
3. Reference the originating TypeScript in `packages/features/`, `packages/trpc/server/routers/viewer/`, `apps/api/v2`, `packages/prisma/schema.prisma` — as **capabilities to port**, not to reproduce or keep in version-compat.
4. Write `design.md` with the FastAPI/SQLAlchemy/Alembic technical spec.
5. Write `CLAUDE.md` with feature-specific instructions.
6. Initialize `implementation.md` with `## Status: not-started`.
7. Ask the user to review before implementing.

## Updating Spec Files

### implementation.md — after completing each piece
```markdown
## Status: in-progress

## Completed
- [x] SQLAlchemy model for EventType
- [x] Alembic migration

## In Progress
- FastAPI cancel endpoint

## Next Steps
1. ...contract (domain service / MCP)

## Session Notes
### 2026-01-15
- Done: added model, created migration
- Next: implement cancel service in `python/domain/bookings/`
```

### decisions.md — when choosing between approaches
```markdown
## ADR-001: Use a SQLAlchemy column + enum

### Context
Need to store the setting on the EventType model.

### Options
1. Dedicated column — typed, queryable
2. JSON metadata — no migration, less type-safe

### Decision
Dedicated enum column (SQLAlchemy Enum), Alembic migration.

### Consequences
- New migration
- Service validates per setting

### Dependencies
- None beyond SQLAlchemy 2.x
```

## Finalizing a Spec -> to Domain

When a feature is complete and reviewed, **copy the finalized `docs/` into each owning domain** so docs live next to the code:

```
cp python/specs/{feature}/docs/README.md python/domain/{domain}/docs/{feature}.md
```

- If the feature spans multiple domains, copy `docs/` into *each* owning domain.
- Ensure the copied doc kept the `## Dependencies` section and any migration reference current.
- Keep the canonical spec in `python/specs/`; the domain copy is the co-located reference.

## Don't (Spec-Driven Development)

- Don't implement features without checking `design.md` first
- Don't skip updating `implementation.md`
- Don't make architecture decisions without an ADR in `decisions.md`
- Don't introduce a second ORM or legacy/compatibility shims from the TS origin
- Don't let a dependency appear silently — every dependency is recorded in spec + docs (SQLA2 default).