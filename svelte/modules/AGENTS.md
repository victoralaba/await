# Modules: Index

Each subfolder is a frontend module aligned with a Python bounded domain. Read a module's `AGENTS.md` before working in it. The parent [`svelte/AGENTS.md`](../AGENTS.md) defines the cross-cutting rules.

Suggested layout inside a module once code exists:

```
modules/{domain}/
├── AGENTS.md
├── routes/        # SvelteKit route fragments owned by this module
├── components/    # Svelte components used only by this module
├── stores/        # State (runes-based) for this module
├── api/           # Thin wrappers over the generated client
├── specs/         # Symlink to ../../specs/_templates, per-feature specs
└── index.ts       # The module's public exports
```
