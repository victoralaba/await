# Spec-Driven Development Workflow (Svelte Frontend)

This workflow is **opt-in**. Use it when explicitly requested ("use spec-driven development" or "follow the spec workflow").

The frontend is a **fresh, module-first build** (see `svelte/AGENTS.md`). Specs live in `svelte/specs/`, docs in `svelte/docs/`. Backend specs live in `python/specs/`, and a frontend spec must link the backend spec it depends on.

## Design documents

```
svelte/specs/{feature}/
├── CLAUDE.md          # Feature-specific instructions (read this first)
├── design.md          # The specification (source of truth)
├── implementation.md  # Current status and what is done
├── decisions.md       # ADR-### records
├── prompts.md         # Reusable prompts
├── future-work.md     # What is deferred
└── docs/              # Reference doc, promoted to the module when finalized
```

## Standard stack

SvelteKit and Svelte 5 (runes), TypeScript strict, Tailwind CSS, a client generated from the Python OpenAPI schema, Vitest and Playwright.

## Dependency discipline (REQUIRED)

1. Record any new npm dependency in the spec's `## Dependencies` and in `svelte/docs/STATUS.md`.
2. Dependency-affecting choices get an ADR in `decisions.md`.
3. Keep `svelte/AGENTS.md` and `svelte/docs/` current.

## Creating a new spec

1. `cp -r svelte/specs/_templates svelte/specs/{feature-name}`
2. Read `svelte/docs/AGENTS.md` and the owning module's `svelte/modules/{domain}/AGENTS.md`.
3. Read the backend contract: `python/docs/api/{domain}.md`.
4. Write `design.md`: routes, components, state, API calls, accessibility and i18n notes.
5. Write the spec's `CLAUDE.md` with feature-specific instructions.
6. Set `implementation.md` to `## Status: not-started`.
7. Ask the user to review before implementing.

## Finalizing a spec

Copy the spec's `docs/` into `svelte/docs/features/{name}.md` and into the owning module, and update `svelte/docs/contracts/{domain}.md` with the final consumed contract.
