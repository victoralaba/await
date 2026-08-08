# Workflows & Automation — API

Domain: `python/domain/workflows/` · Source of truth: `python/domain/workflows/AGENTS.md`

Triggered, durable logic — home of scheduled jobs (reminders, webhooks) that migrate from GitHub-cron to Celery Beat / APScheduler in Python.

## Contract

FastAPI — SQLAlchemy 2.x — TBD (derive from `domain/workflows/AGENTS.md`).

Dependencies: SQLAlchemy 2.x (pinned).