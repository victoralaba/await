# CLAUDE.md: {Feature Name}

## Project Context

{What this feature does and which module(s) it touches}

## Read First

1. `svelte/docs/AGENTS.md`
2. `svelte/specs/{feature}/design.md`
3. `svelte/specs/{feature}/implementation.md`
4. `svelte/modules/{domain}/AGENTS.md`
5. `python/docs/api/{domain}.md` (the backend contract)

## Code patterns

- Svelte 5 runes, TypeScript strict.
- Types come from the generated API client. Do not hand-write backend types.
- All user-facing strings go through the i18n layer.
