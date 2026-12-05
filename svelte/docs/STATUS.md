# Svelte Frontend: STATUS

Running board of active specs, planned work and dependency decisions. Update when work starts, lands, or a dependency changes.

## Active specs

- (none yet)

## Planned surface

- [ ] App shell: SvelteKit scaffold, layout, i18n, theming
- [ ] `identity`: sign in and session handling
- [ ] `bookings`: public booker flow (first user-facing slice)
- [ ] `events`: event type management
- [ ] `availability`: schedules and calendars

## Dependency board

| Dependency | Status | Owner doc |
|---|---|---|
| SvelteKit and Svelte 5 | proposed | `AGENTS.md` |
| TypeScript (strict) | proposed | `AGENTS.md` |
| Tailwind CSS | proposed | `AGENTS.md` |
| OpenAPI client generator | to decide (ADR needed) | `AGENTS.md` |
| Vitest, Playwright | proposed | `AGENTS.md` |
| Linter and formatter | to decide | `AGENTS.md` |

## Open questions

- Which OpenAPI client generator to use.
- How the Svelte app is served relative to the Python API (same origin or separate).
