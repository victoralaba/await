# Python Backend — STATUS · What Is Currently on the Table

A running board of active specs, pending ports, and open dependency decisions. Update when work starts/lands or a dependency changes.

## Active specs

- [ ] `cancellation-reason-requirement` — `implementation.md` Status: `not-started` (Python port). Domains: `events` (primary), `bookings` (related).

## Backend surface planned (capabilities to port from TS origin)

These are the scheduling/business primitives of the original Node backend, to be reimplemented in Python. Each maps to a `domain/`.

### Scheduled / cron jobs (originally GitHub-cron → in Python use Celery Beat / APScheduler)
- [ ] Booking reminders (send upcoming-booking reminders)
- [ ] Schedule-aware email / SMS / WhatsApp reminders
- [ ] Webhook triggers (process queued webhook deliveries)
- [ ] App-metadata sync (app-store metadata refresh)
- [ ] SMS price polling
- [ ] Monthly digest email
- [ ] Downgrade users (subscription lapse)
- [ ] Timezone-change prompts

### Core cross-cutting
- [ ] `identity` — scoped token minting/validation
- [ ] `platform` — audit sink, rate limits, observability
- [ ] `events` + `bookings` — the transactional scheduling core

## Dependency board

| Dependency | Status | Owner doc |
|---|---|---|
| FastAPI | in use | `docs/AGENTS.md` |
| **SQLAlchemy 2.x (ORM)** | **pinned / required** | `docs/AGENTS.md`, spec templates |
| Alembic | used for migrations | `docs/AGENTS.md` |
| Pydantic v2 | in use | `docs/AGENTS.md` |

> **Dependency notice:** any new or upgraded dependency must be logged here and in the owning spec's `## Dependencies`. Do not introduce a second ORM.

## Recently decided
- Docs are centralized in `python/docs/` (AGENTS.md index, `api/{domain}.md`, `features/`, `guide/`).
- GitHub Actions for the live workflows are archived to `python/archive/github-actions/`; the Node CI is retired.