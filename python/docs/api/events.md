# Event Types — API

Domain: `python/domain/events/` · Source of truth: `python/domain/events/AGENTS.md`

The catalog of bookable things: rules, hosts, locations, scheduling shape. Owns `EventType` (incl. `requires_cancellation_reason`).

## Contract

FastAPI — SQLAlchemy 2.x — TBD (derive from `domain/events/AGENTS.md`).

Dependencies: SQLAlchemy 2.x (pinned). No new deps pending.