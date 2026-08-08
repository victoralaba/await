# Python Backend — Domain-First Architecture

This directory holds the Python/FastAPI rewrite of the backend, organized by **bounded domain**, not by technical layer. Each domain owns its data model, business logic, API surface, and (where applicable) its agent tools — giving each domain a self-contained mental model.

> **Docs hub:** the centralized docs/index lives in [`python/docs/AGENTS.md`](docs/AGENTS.md) (per-domain API docs in `docs/api/{domain}.md`, finalized features in `docs/features/`, guides in `docs/guide/`, active work in `docs/STATUS.md`). Spec-driven workflow: [`python/SPEC-WORKFLOW.md`](SPEC-WORKFLOW.md).

## Domains

| Domain | Folder | One-line mental model |
|---|---|---|
| Identity & Access | `identity/` | Who you are, what you may do, under what scopes. |
| Organizations & Tenancy | `organizations/` | The tenant boundary: teams, orgs, memberships, workspace settings. |
| Event Types | `events/` | The catalog of bookable things: rules, hosts, locations, scheduling shape. |
| Availability & Scheduling | `availability/` | When time is free or busy, across schedules, calendars, OOO, travel. |
| Bookings | `bookings/` | The transactional core: a reservation, its lifecycle and seats. |
| Integrations & App Store | `integrations/` | 150+ external adapters (calendars, video, CRM, payments) behind one seam. |
| Workflows & Automation | `workflows/` | Triggered, durable logic — the home of the agentic platform. |
| Billing & Credits | `billing/` | Money in, money out, credits, plan tiers, metering. |
| Platform, Observability & Trust | `platform/` | Ops, rate limits, audits, reports, deployments, the public platform API. |
| Communication | `communication/` | The speak-to-users layer: email, SMS, notifications, i18n. |
| Agentic Platform | `ai/` | The agent runtime, MCP surface, policy engine, memory. |

Each has its own `AGENTS.md` describing the domain in fullness. **Read a domain's `AGENTS.md` before working in it.**

## Cross-cutting rules

- **No shared database.** Domains own their tables. Cross-domain reads go through the owning domain's service or a published read model — never another domain's ORM models directly.
- **Scoped tokens, not user credentials.** Agents, integration apps, and services authenticate with per-scope, revocable tokens minted by `identity`. Never reuse a user's session credential for service-to-service or agent work.
- **No legacy/compatibility surface.** This is a fresh build — no existing users, no `v1`/`v2` versioning, no date-stamped resource folders, no API-version negotiation. Emit a single, current contract; do not reproduce version shims from the TS origin. The TS `apps/api/v2` and its `2024-MM-DD` resources document the *capabilities* to port, not the versioning scheme.
- **Versioned, declarative migrations.** Alembic with autogenerate (or Atlas/dbmate) for the common case. No hand-written `.sql` unless it's a data backfill or a hotfix. Every migration is a security/review artifact, not just convenience.
- **One contract, two transports.** Domain tool surfaces are exposed as both an internal service API and an MCP/OpenAPI tool surface the agent layer can consume.
- **Audit by default.** Every write — human or agent — emits an audit event. The `platform` domain is the canonical sink.
- **Zero-trust integration apps.** Integration adapters (in `integrations/`) are unprivileged clients of the platform. They get scoped credentials, sandboxed execution, and cannot assume trust from the host domain.

## Dependencies (REQUIRED discipline)

- **ORM: SQLAlchemy 2.x — pinned.** Do not introduce a second ORM. Models, queries, and types use SQLAlchemy 2.x throughout.
- Web/API: **FastAPI**; contracts in **Pydantic v2**; migrations via **Alembic**.
- **Every dependency is a tracked change.** Adding/upgrading a dependency (PyPI package, ORM/async driver, storage, queue, cache) requires:
  1. an entry in the owning spec's `## Dependencies` (see `python/specs/_templates/design.md`),
  2. an ADR in `decisions.md` if the choice matters,
  3. an update to the dependency board in `python/docs/STATUS.md`.
- Never let a dependency appear in code without being recorded. The ORM pin (SQLAlchemy 2.x) is the standing constraint; deviations are an ADR-level decision.

## Before starting work in a domain

1. Read that domain's `AGENTS.md`.
2. Read this file for the cross-domain contracts.
3. Check the originating TypeScript code in `packages/features/<area>`, `packages/trpc/server/routers/viewer/<area>`, and the relevant Prisma models in `packages/prisma/schema.prisma` for the behavior you must preserve.
4. Don't add features not described in the domain's `AGENTS.md` without updating it first.

## A note on the rewrite itself

This is a **fresh build, not a migration**: there is no existing user base, no `v1`/`v2`, no date-stamped version folders, no API-version negotiation, and no need to keep old versions returning their original shapes. The TypeScript scheduling core is the *reference for capabilities*, not a system to keep parity with. Build each domain greenfield in Python; the TS `apps/api/v2` `2024-MM-DD` resources and `packages/features` modules document *what* the platform does, not a versioning scheme to reproduce. The agent-friendly strangler-fig ordering (`ai` first, identity foundation) still applies — it just no longer needs back-compat shims.
