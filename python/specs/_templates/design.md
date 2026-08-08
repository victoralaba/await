# {Feature Name} Design

## Overview

{what this feature does in 2-3 sentences, and which domain(s) it belongs to}

## Problem Statement

{What problem does this solve? Why build this?}

## User Stories

- As a {actor}, I want to {action} so that {benefit}

## Technical Design

### Domain Ownership

- **Primary domain:** `python/domain/{domain}/` (list the owning domain from `python/docs/AGENTS.md`)
- **Related domain(s):** {other domains that own parts of this feature, if any}
- Cross-domain reads go through the owning domain's service or a published read model — never another domain's ORM models directly.

### Database Changes

- ORM: **SQLAlchemy 2.x** (`python/domain/{domain}/{model}.py`).
- Migration: an Alembic migration (autogenerate preferred). No hand-written SQL except data backfills or hotfixes.
- Describe the new/changed tables, columns, and enums, and the owning domain.

### Backend / API Changes

- FastAPI route(s) on the HTTP contract, plus the same capability on the internal service / MCP tool surface (one contract, two transports).
- Request/response schemas in Pydantic v2.
- Auth: scoped token minted by `identity`; never reuse a user session credential.
- Every write emits an audit event to the `platform` domain.

### UI / Frontend

- The Next.js web frontend is **out of scope** for this Python rewrite; it stays in TypeScript at the repo root.
- If the frontend consumes this feature, list only the contract it reads (endpoint / schema field) — do not design `apps/web` components here.

## Edge Cases

{Important edge cases}

## Out of Scope

{explicitly NOT included, including any legacy or compatibility shims — this ground-up build emits a single current contract}

## Dependencies

- {None, or list new/changed libraries and why}

> **Dependency notice:** if this feature introduces or changes a dependency (new PyPI package, ORM/async driver, storage, queue, cache, etc.), record it here, add it to the committed dependency manifest for the repo, and note the change in `python/docs/` so every doc that references it stays current. As of this build the ORM is pinned to **SQLAlchemy 2.x** — do not introduce a second ORM.