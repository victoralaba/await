# Svelte Frontend: Spec-First Development

Design docs that drive the SvelteKit frontend. Docs live centrally in `svelte/docs/`. Specs are the working designs.

## How it works

1. Before building a feature, copy the template into a new spec folder.
2. Read the design before writing code.
3. Track progress in `implementation.md`.
4. Record decisions in `decisions.md`.
5. When finalized, ship the doc to `svelte/docs/` and the owning module.

## Starting a new feature

```bash
cp -r svelte/specs/_templates svelte/specs/{feature-name}
```

## File structure

| File or folder | Purpose |
|---|---|
| `CLAUDE.md` | Instructions for the agent on this feature |
| `design.md` | Source of truth: what to build and how |
| `implementation.md` | Progress: done, in progress, blocked |
| `decisions.md` | ADRs |
| `prompts.md` | Reusable prompts |
| `future-work.md` | Deferred ideas |
| `docs/` | Reference doc, copied to the module when finalized |

## Scope

Frontend only. Backend behavior is specified in `python/specs/`. List only the contract this feature consumes.
