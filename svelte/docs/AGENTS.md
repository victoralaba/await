# Svelte Frontend: Docs and Conventions

Central hub for the SvelteKit frontend. Source of truth for each module lives in `svelte/modules/{domain}/AGENTS.md`.

```
svelte/docs/
├── AGENTS.md     # you are here: index, conventions
├── STATUS.md     # active specs, roadmap, dependency board
├── contracts/    # per-domain backend contract consumed: contracts/{domain}.md
├── features/     # finalized feature docs
└── guide/        # setup, testing, new-module onboarding
```

## Modules

| Module | Contract doc | Code |
|---|---|---|
| Identity | [contracts/identity.md](contracts/identity.md) | `modules/identity/` |
| Organizations | [contracts/organizations.md](contracts/organizations.md) | `modules/organizations/` |
| Events | [contracts/events.md](contracts/events.md) | `modules/events/` |
| Availability | [contracts/availability.md](contracts/availability.md) | `modules/availability/` |
| Bookings | [contracts/bookings.md](contracts/bookings.md) | `modules/bookings/` |
| Integrations | [contracts/integrations.md](contracts/integrations.md) | `modules/integrations/` |
| Workflows | [contracts/workflows.md](contracts/workflows.md) | `modules/workflows/` |
| Billing | [contracts/billing.md](contracts/billing.md) | `modules/billing/` |
| Platform | [contracts/platform.md](contracts/platform.md) | `modules/platform/` |
| Communication | [contracts/communication.md](contracts/communication.md) | `modules/communication/` |
| AI | [contracts/ai.md](contracts/ai.md) | `modules/ai/` |

## Conventions

See [`svelte/AGENTS.md`](../AGENTS.md) for the cross-module rules and the dependency discipline. Backend counterparts are indexed in [`python/docs/AGENTS.md`](../../python/docs/AGENTS.md).

## When to add or update a doc

- **Feature landed:** copy its spec `docs/` into the owning module and `features/`.
- **Consumed API changed:** update `contracts/{domain}.md`.
- **Dependency changed:** record it in the spec, in `STATUS.md`, and here if it affects conventions.
