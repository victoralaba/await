# CLAUDE.md — {Feature Name}

## Project Context

{Brief description of what this feature does and which domain(s) it touches}

## Read First

1. `python/docs/AGENTS.md` — the Python backend index & conventions
2. `python/specs/{feature}/design.md` — the source-of-truth design
3. `python/specs/{feature}/implementation.md` — current progress
4. `python/domain/{domain}/AGENTS.md` — owning domain's rules

## Code Patterns

- FastAPI, **SQLAlchemy 2.x**, Alembic, Pydantic v2.
- Domain-first: put code in the owning `python/domain/{domain}/` folder; never reach into another domain's ORM directly.
- {Key patterns to follow, reference implementations}

## Dependencies

- {List any deps this feature needs/touches, or "none"}

> **Dependency notice:** Adding/upgrading a dependency requires updating the spec's `## Dependencies` section and the repo dependency docs. ORM is pinned to SQLAlchemy 2.x — do not introduce a second ORM.

## Don't

- Don't add features not in design.md
- Don't introduce legacy/version-shim surfaces from the TS origin
- Don't skip tests
- {Feature-specific don'ts}