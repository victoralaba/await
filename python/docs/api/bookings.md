# Bookings — API

Domain: `python/domain/bookings/` · Source of truth: `python/domain/bookings/AGENTS.md`

The transactional core: a reservation, its lifecycle and seats. Owns the cancel service (incl. cancellation-reason validation).

## Contract

FastAPI — SQLAlchemy 2.x — TBD (derive from `domain/bookings/AGENTS.md`).

Dependencies: SQLAlchemy 2.x (pinned).