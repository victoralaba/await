# {Feature Name}

## Overview

{Brief description of what this feature does, its owning domain, and the contract it exposes}

## Backend Contract

### API

- `{method} {path}` — {what it does; request/response schema}

### Service / MCP

- {Internal service method or MCP tool surface; one contract two transports}

## Database

- Models: `python/domain/{domain}/{model}.py`
- Migration: `{Alembic revision id}`

## Behavior

{Description of the business logic and edge cases}

## Configuration

| Option | Description | Default |
|--------|-------------|---------|
| {option} | {description} | {default} |

## Dependencies

- {List deps this feature relies on, or "none"}

> **Dependency notice:** keep this aligned with the spec's `## Dependencies`. The ORM is SQLAlchemy 2.x.