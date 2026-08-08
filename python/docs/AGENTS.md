# Python Backend — Docs & Conventions

This is the **central hub** for the Python/FastAPI backend migration. Documentation is centralized here and decentralized by topic/domain; the source of truth for each domain lives in `python/domain/{domain}/AGENTS.md`.

**Docs structure**

```
python/docs/
├── AGENTS.md        # <-- you are here: index + backend conventions + current work
├── STATUS.md        # "what is currently on the table" — active specs & roadmap
├── api/             # per-domain API surface: api/{domain}.md (one per bounded domain)
├── features/        # finalized feature docs (copy of a finalized spec's docs/) — features/{name}.md
└── guide/           # how-to/build guides (setup, testing, alembic, new-domain onboarding)
```

## Standard stack (the defaults)

- **Web/API:** FastAPI, schemas in **Pydantic v2**.
- **ORM:** **SQLAlchemy 2.x** — pinned. Do **not** introduce a second ORM.
- **Migrations:** Alembic (autogenerate preferred); no hand-written SQL except data backfills/hotfixes.
- **Layout:** domain-first under `python/domain/{domain}/`. Cross-domain reads go through the owning
  domain's service or published read model — never another domain's ORM models directly.
- **Auth:** scoped tokens minted by `identity`; never reuse a user session credential.
- **Audit:** every write (human or agent) emits an audit event to `platform`.

> Follow `python/AGENTS.md` for the full cross-domain contract; this file is the human/agent index.

## Bounded domains

Each domain has a per-domain API doc under `api/` (linked) and an authoritative `domain/{domain}/AGENTS.md`.

| Domain | API doc | SQLAlchemy 2.x surface |
|---|---|---|
| Identity & Access | [`api/identity.md`](api/identity.md) | `domain/identity/` |
| Organizations & Tenancy | [`api/organizations.md`](api/organizations.md) | `domain/organizations/` |
| Event Types | [`api/events.md`](api/events.md) | `domain/events/` |
| Availability & Scheduling | [`api/availability.md`](api/availability.md) | `domain/availability/` |
| Bookings | [`api/bookings.md`](api/bookings.md) | `domain/bookings/` |
| Integrations & App Store | [`api/integrations.md`](api/integrations.md) | `domain/integrations/` |
| Workflows & Automation | [`api/workflows.md`](api/workflows.md) | `domain/workflows/` |
| Billing & Credits | [`api/billing.md`](api/billing.md) | `domain/billing/` |
| Platform, Ops & Trust | [`api/platform.md`](api/platform.md) | `domain/platform/` |
| Communication | [`api/communication.md`](api/communication.md) | `domain/communication/` |
| Agentic Platform | [`api/ai.md`](api/ai.md) | `domain/ai/` |

See `STATUS.md` for the currently on-the-table work and open dependencies.

## Dependency discipline (REQUIRED)

- Each feature spec records its dependencies in `## Dependencies` (see `python/specs/_templates/design.md`).
- The ORM stays pinned to **SQLAlchemy 2.x**; a new/parallel ORM is not allowed.
- Adding or upgrading a dependency (PyPI package, driver, storage, queue, cache) is a tracked change:
  update the spec, this hub, and the status board. Never let a dependency appear silently.
- Dependency-affecting decisions get an ADR in the owning spec's `decisions.md`.

## When to add/update a doc

- **Feature landed** → its `docs/` is copied into each owning domain (see `python/SPEC-WORKFLOW.md`, "Finalizing a Spec → Domain"), and referenced from `features/`.
- **New/changed API surface** → update the owning `api/{domain}.md`.
- **New/changed dependency** → record it in the spec + here + `status/`.
- **Authoritative behavior** → always reference the owning `domain/{domain}/AGENTS.md`.