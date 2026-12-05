# Svelte Frontend: Domain-Aligned Architecture

This directory holds the SvelteKit rewrite of the web frontend. It sits beside [`python/`](../python/AGENTS.md) and mirrors its layout: the same bounded domains, the same docs hub, the same spec-first workflow. Where `python/` owns the backend contract, `svelte/` owns how that contract is presented and used.

> **Docs hub:** [`svelte/docs/AGENTS.md`](docs/AGENTS.md) (consumed contracts in `docs/contracts/{domain}.md`, finalized features in `docs/features/`, guides in `docs/guide/`, active work in `docs/STATUS.md`). Spec workflow: [`svelte/SPEC-WORKFLOW.md`](SPEC-WORKFLOW.md).

## Domains

Frontend modules use the same names as the Python domains. Each module in `modules/{domain}/` has its own `AGENTS.md`. **Read it before working in that module.**

| Module | Python counterpart | One-line mental model |
|---|---|---|
| `identity/` | `python/domain/identity` | Sign in, sessions, scoped tokens, account security. |
| `organizations/` | `python/domain/organizations` | Workspaces, teams, memberships. |
| `events/` | `python/domain/events` | Managing the catalog of bookable event types. |
| `availability/` | `python/domain/availability` | Schedules, calendars, free/busy. |
| `bookings/` | `python/domain/bookings` | Public booker flow and booking lifecycle. |
| `integrations/` | `python/domain/integrations` | App store and connection flows. |
| `workflows/` | `python/domain/workflows` | Workflow builder and run history. |
| `billing/` | `python/domain/billing` | Plans, credits, payments. |
| `platform/` | `python/domain/platform` | Settings, audit views, admin. |
| `communication/` | `python/domain/communication` | Notification prefs, templates, i18n. |
| `ai/` | `python/domain/ai` | In-app agent chat and confirmation UX. |

## Cross-cutting rules

- **The backend contract is the source of truth.** Types and API clients are generated from the Python OpenAPI schema. Never hand-write a type that the backend already defines.
- **No business rules in the UI.** Permissions, validation and scheduling logic live in `python/`. The frontend may mirror validation for UX, but the server decides.
- **Scoped tokens, never ambient credentials.** The UI authenticates with the session or token minted by `identity`. Agent actions shown in the UI always display who acted (human or named agent token).
- **No silent state changes.** Any booking, reschedule or cancellation flow shows confirmation, and surfaces the resulting notification status.
- **Minimal disclosure.** Views show free/busy by default. Event detail is shown only when the viewer's scope allows it.
- **Modules do not import each other's internals.** Cross-module use goes through a module's public `index` export or shared `lib/`.
- **Accessibility and i18n from the start.** Every user-facing string goes through the i18n layer. No hard-coded copy in components.
- **No legacy surface.** This is a fresh build. Do not port React or Next.js patterns, `trpc` bindings, or versioned API shims.

## Standard stack (proposed defaults)

- **Framework:** SvelteKit with Svelte 5 (runes), TypeScript strict.
- **Styling:** Tailwind CSS.
- **API client:** generated from the Python OpenAPI schema (tool to be chosen and logged in an ADR).
- **Tests:** Vitest (unit and component), Playwright (end to end).
- **Lint and format:** Biome, or ESLint plus Prettier (decide once, log in STATUS).

## Dependencies (REQUIRED discipline)

Every dependency is a tracked change. Adding or upgrading an npm package requires:

1. an entry in the owning spec's `## Dependencies` (see `specs/_templates/design.md`),
2. an ADR in `decisions.md` if the choice matters,
3. an update to the dependency board in `docs/STATUS.md`.

Never let a dependency appear in code without being recorded.

## Before starting work in a module

1. Read the module's `AGENTS.md`.
2. Read this file for the cross-module rules.
3. Read the matching backend doc: `python/domain/{domain}/AGENTS.md` and `python/docs/api/{domain}.md`.
4. Check the originating UI in `apps/web` and `packages/features/**` for the behavior to preserve, treating it as a capability reference, not a structure to copy.
5. Do not add screens or features that the module's `AGENTS.md` does not describe. Update it first.

## A note on the rewrite

This is a fresh build. The existing Next.js app in `apps/web` documents what the product does. It is not a codebase to keep parity with, and its React components are not ported line by line.
