# {Feature Name} Prompts

## Sync Implementation Status

Review what's been implemented for {feature} and update `python/specs/{feature}/implementation.md`.

## Generate Tests

Write tests for {service/endpoint}. Follow the domain's pytest/sqlalchemy patterns. Include an Alembic migration test when the schema changes.

## Code Review

Review changes for: type safety (pydantic/my-py), error handling, security (scoped tokens, no secret leaks), edge cases, and cross-domain boundaries (no reads into another domain's ORM models).

## Continue Feature

Continue working on {feature}. Read `python/specs/{feature}/implementation.md` for current status and the owning domain's `AGENTS.md`.

## Update Dependencies

When adding or upgrading a dependency (e.g. a new PyPI package, or a change to SQLAlchemy/async-driver): update the spec's `## Dependencies`, the dependency manifest, and `python/docs/`. Confirm no second ORM is introduced.

## Finalize and Copy Spec to Domain

When the spec is finalized and implementation is complete, copy the feature's `docs/` into each owning domain (see workflow), e.g. `python/domain/{domain}/docs/{feature}.md`.