# Dependency Map (for exploration)

This document maps the **real dependency graph** of the TypeScript monorepo so you can navigate the codebase without guessing. It is built from `package.json` declarations (`@calcom/*` workspace deps) across every app and package, plus known cross-package import edges (e.g. `apps/api/v2`'s tsconfig constraint).

Use it to answer, in order:
- *"What depends on X?"* (downstream blast radius — what breaks if I change X)
- *"What does X depend on?"* (upstream chain — what to read/port before X)
- *"Where do I start reading?"* (advance-reading order)
- *"What's the migration order?"* (extract leaf-ish things first)

**Legend:** `A → B` means `A` depends on `B` (A imports B). Arrows point from consumer to producer.

## 1. The monorepo skeleton — root → apps → packages

Turbo/Yarn workspaces: the root orchestrates; `apps/*` and `packages/*` are workspace members.

```
root (turbo.json, package.json, yarn.lock, biome.json)
 │
 ├── apps/web
 ├── apps/api/v2
 └── apps/docs  (no backend; standalone docs site)
```

## 2. Frontend → APIs (the contract seam)

The web app talks to **two** backend API contracts. This is the seam the migration works behind:

```
apps/web ──┬──▶ packages/trpc        (internal tRPC API — the web app's API)
           └──▶ apps/api/v2          (NOT directly; via fetch to the public REST API)
```

Notes:
- `apps/web` declares `@calcom/trpc` (the internal API + client bindings). The client bindings (`packages/trpc/react`) stay TS; the server routers port to Python.
- `apps/web` does **not** declare `@calcom/api-v2` directly — it reaches the public API via HTTP.

## 3. Web app — full dependency fan-out

`apps/web` is the most connected node. Direct workspace deps:

```
apps/web ──▶ packages/app-store
apps/web ──▶ packages/app-store-cli
apps/web ──▶ packages/features
apps/web ──▶ packages/trpc
apps/web ──▶ packages/prisma
apps/web ──▶ packages/lib
apps/web ──▶ packages/ui
apps/web ──▶ packages/types           (@calcom/types)
apps/web ──▶ packages/testing
apps/web ──▶ packages/dayjs
apps/web ──▶ packages/embeds           (@calcom/embed-{core,react,snippet})
apps/web ──▶ packages/config
apps/web ──▶ packages/tsconfig
apps/web ──▶ packages/platform (sub)   (@calcom/platform-enums, platform-types)
```

Reading: the web app is a backend-heavy consumer — it pulls `features`, `trpc`, `prisma`, `lib`, `app-store` directly into the Next.js process (server components, server actions). That's why the rewrite can't stop at `apps/api/v2` alone; the web process *is* a backend.

## 4. The two backend API surfaces (Layer 2)

```
┌──────────── Public REST API (NestJS) ────────────┐
│ apps/api/v2 ──▶ packages/platform/constants       │
│ apps/api/v2 ──▶ packages/platform/enums          │
│ apps/api/v2 ──▶ packages/platform/types          │
│ apps/api/v2 ──▶ packages/platform/utils          │
│ apps/api/v2 ──▶ packages/platform/libraries  ◀───┤ (re-export shim)
│ apps/api/v2 ──▶ packages/prisma                   │
└───────────────────────────────────────────────────┘

┌──────────── Internal tRPC API ───────────────────┐
│ packages/trpc ──▶ packages/i18n                    │
│ (routers in packages/trpc/server import features/  │
│  app-store/lib/prisma at runtime via path aliases) │
└───────────────────────────────────────────────────┘
```

**Critical constraint — `apps/api/v2` tsconfig:** it lacks path mappings for `@calcom/features` and `@calcom/trpc`, so it **cannot import them directly**. It must import them through `packages/platform/libraries/index.ts` (the re-export shim). The root `AGENTS.md` documents this as "API v2 Imports." This shimming is the first thing that simplifies when `features` becomes Python services reachable over HTTP.

## 5. Backend logic fan-out (Layer 3) — the heart

### packages/features — the engine room

Declared direct deps:
```
packages/features ──▶ packages/lib
packages/features ──▶ packages/trpc
packages/features ──▶ packages/ui
packages/features ──▶ packages/i18n
packages/features ──▶ packages/dayjs
packages/features ──▶ packages/testing
packages/features ──▶ packages/atoms  (@calcom/atoms, lives under packages/platform/atoms)
```

Reverse deps (who depends on `features`):
```
apps/web ──────────▶ packages/features
packages/app-store ─▶ packages/features
packages/app-store/stripepayment ─▶ packages/features
packages/platform/libraries ─▶ packages/features   (the shim feeding apps/api/v2)
```

Reading: `features` is ImportedUp by web, app-store, and the platform shim (which feeds `apps/api/v2`). It is the central node — *every* path eventually lands here.

### packages/app-store — the integration tier

Declared direct deps:
```
packages/app-store ──▶ packages/features
packages/app-store ──▶ packages/lib
packages/app-store ──▶ packages/i18n
packages/app-store ──▶ packages/ui
packages/app-store ──▶ packages/types
packages/app-store ──▶ packages/dayjs
packages/app-store ──▶ packages/testing
packages/app-store ──▶ packages/prisma            (many adapters → prisma directly)
packages/app-store ──▶ packages/*video (dailyvideo, office365video, zoomvideo)  ← these live INSIDE app-store
```

Reverse deps:
```
apps/web ──────────────────────▶ packages/app-store
packages/app-store/stripepayment ─▶ packages/app-store  (internal sub-package)
```

Reading: app-store is wide (152 adapters) but shallow — it leans on `features`/`lib`/`prisma`, and `ui` for render paths. Each adapter is a separate workspace package; the *aggregate* `packages/app-store` package re-exports them.

### packages/app-store-cli — the generator

```
packages/app-store-cli ──▶ packages/lib
```
Reverse deps: `apps/web` only. The CLI *generates* `packages/app-store/*.generated.ts`; never hand-edit those.

### packages/lib — backend utilities

Declared direct deps:
```
packages/lib ──▶ packages/config
packages/lib ──▶ packages/dayjs
packages/lib ──▶ packages/i18n
packages/lib ──▶ packages/tsconfig
packages/lib ──▶ packages/types
```

Reverse deps (very wide): `apps/web`, `packages/features`, `packages/ui`, `packages/emails`, `packages/testing`, `packages/app-store` (and ~55 app-store adapters), `packages/app-store-cli`, `packages/platform/libraries`.

Reading: `lib` is the leaf-most backend utilities layer. Almost everything reaches it. **Migration tactic:** split `lib`'s files by responsibility and fold them into the matching Python domain (calendar service → `integrations`, rate-limit + crypto + cookie → `identity`/`platform`), rather than porting it as one blob.

### packages/platform/* — the shim set (consumed by apps/api/v2)

```
packages/platform/atoms      ──▶ packages/i18n
packages/platform/constants  (leaf)
packages/platform/enums      ──▶ packages/platform/constants
packages/platform/types      ──▶ packages/platform/{constants,enums}
packages/platform/utils      ──▶ packages/platform/{constants,types}
packages/platform/libraries  ──▶ packages/features, packages/lib, packages/i18n   ←── re-export shim (HUB)
```
Reverse dep: only `apps/api/v2` imports `platform/libraries`. The other platform sub-packages feed `apps/api/v2` typed-without-features.

### packages/emails / packages/sms — send orchestration

```
packages/emails ──▶ packages/{dayjs,lib,testing,tsconfig,types}
packages/emails ──▶ packages/sms  (??; declared @calcom/sms on emails; verify)
```
Reverse deps: `packages/app-store/stripepayment` imports `@calcom/emails`. The web app references `emails` via `packages/features` (which orchestrates sending).
→ Migrate orchestration to Python `communication/`; templates may stay TS-rendered initially.

### packages/i18n — internationalization catalog

```
packages/i18n ──▶ packages/tsconfig
```
Reverse deps (wide): `features`, `trpc`, `app-store` (and many adapters), `testing`, `emails`, `platform/atoms`, `platform/libraries`, `lib`, and `apps/web` (via those).
→ `locales/en/common.json` is the canonical English strings catalog. Referenced by AGENTS.md rule (all UI strings added here). Owned by Python `communication/` for orchestration; catalogs stay as source-of-truth files.

### packages/prisma — data + schema

Declared direct deps: none workspace (depends on `@prisma/client`, etc.).
Reverse deps (very wide): `apps/web`, `apps/api/v2`, `packages/features/auth`, `packages/testing`, and **33 app-store adapters** (calendar/video/CRM adapters that touch `Credential`, `SelectedCalendar`, etc. directly).

Reading: `prisma` is **directly imported by 33 adapters**, not just by `features`/`web`/`api`. Moving the schema per-domain affects how every one of those adapters queries its own tables. Confirms the migration plan: app-store adapter generation must be regenerated against the per-domain Python models, not hand-ported.

### packages/ui / coss-ui — design system (frontend — stays TS)

```
packages/ui     ──▶ packages/{lib,config,tsconfig}
packages/coss-ui (root-like; consumes shadcn)
```
Reverse deps: `apps/web`, `packages/features`, `packages/app-store` (and a few adapters that render settings UI).
→ Frontend-only; not ported. (Note: AGENTS.md mandates direct imports, never barrel — `@calcom/ui/components/button`.)

### packages/types, dayjs, config, tsconfig, testing, debugging, embeds, kysely — supporting

- `packages/types` — leaf type defs (`.d.ts` for `App`, `Calendar`, `Booking`, `Webhook`, …). Reverse deps: web, app-store, lib, emails. → Becomes Pydantic schemas per Python domain.
- `packages/dayjs`, `config`, `tsconfig` — config/leaf libs.
- `packages/testing` ──▶ `i18n, lib, prisma, tsconfig`. Test helpers (Vitest/Playwright).
- `packages/kysely` — SQL builder for cases beyond Prisma.
- `packages/debugging`, `embeds` — frontend / dev aids; not ported.

## 6. The full picture — condensed graph

Reading downward = depends-on. Hubs get darker with traffic.

```
            apps/web                 apps/api/v2
           ┌───┴───┐                     │
           │       │                     │
       ┌───▼─┐ ┌─▼──────┐ ┌───┐    ┌──────▼──────┐
       │trpc │ │app-store│ │docs│  │platform/*    │
       │     │ │ +cli    │ │    │  │(libraries→   │
       └─┬───┘ └────┬───┘ └────┘  │ features)    │
         │         │               └──────┬───────┘
         │      ┌──┴──┐                  │
         ▼      ▼     ▼                  ▼
   ┌──────────┐┌──────┐┌─────────┐┌──────────────┐
   │features  ││lib   ││ i18n    ││ features     │  ←── same hub, reached twice
   └──┬───┬───┘└──────┘└─────────┘└──────────────┘
    ▲ │   │
    │ │   └──▶ prisma (features' own imports incl. features/auth)
    │ ▼
    │ ui (features holds render helpers)
    ▼
   ...app-store adapters ──▶ prisma (33 adapters direct)
                              │
                              ▼
                        DATA (schema.prisma + 596 migrations)
```

Key takeaways:
1. **`packages/features` is the gravity well** — web, app-store, and `platform/libraries` (→apps/api/v2) all converge on it. This is *the* bulk of the rewrite and the reason "port only `apps/api/`" is wrong.
2. **`packages/prisma` is imported directly by 33 app-store adapters** — schema per-domain changes ripple into adapter generation, not just into `features`.
3. **`packages/lib` is the leaf backend utilities layer** — widest reverse fan-out; split by responsibility into the matching Python domain instead of porting whole.
4. **`packages/platform/libraries` is a shim** whose only purpose is letting `apps/api/v2` reach `packages/features`. It disappears (or thins to OpenAPI calls) when features move to Python.
5. **`trpc` and `app-store` both depend on `features`** — the engine room sits below both API-adjacent layers, which is why migrating features is the hard/risky/valuable work.

## 7. Exploration order — where to start reading

When the goal is to *understand* a domain so you can port it, read upstream from the domain's outward-facing surface downward to data:

1. **Entry** — `apps/api/v2/src/modules/<area>` (typed REST contract, if it exists for that domain) and/or `packages/trpc/server/routers/viewer/<area>` (internal contract).
2. **Logic** — `packages/features/<area>` (the actual behavior).
3. **Utilities** — `packages/lib/<file>` hits discovered while reading step 2.
4. **Data** — the relevant models in `packages/prisma/schema.prisma` and any historical migration in `packages/prisma/migrations/` that shaped them (the `regions/` represented by filenames).
5. **Adapters** — `packages/app-store/<adapter>` for any external system the domain touches (calendars, video, CRM, payments).

Per-domain cheat sheet (which TS to read first) is in `PLATFORM_MAP.md` → "Domain → TS-source reference."

## 8. Migration order — extract from leaves upward, with one net-new branch

Dependency-wise, the safest first extractions are things the *rest* of the system doesn't depend on heavily, plus the one net-new branch (`ai/`). Recommended order:

1. **`ai/` (net-new)** — no inbound TS deps, no fidelity risk. Build behind the platform's scoped-token seam (`identity`) and the `platform` audit sink. Payoff: agentic value lands first, proves the multi-service seam.
2. **`identity/` (foundation)** — port scoped-token minting + `authorize(...)` first; everything else (agents, integrations, services) consumes it. High security risk, low upstream TS coupling *as a service* (because everyone calls `authorize`, not its internals).
3. **`platform/` public API surface** — port `apps/api/v2` modules (it's already REST; backward-compat shim required). Lowers `platform/libraries` shim → OpenAPI gradually.
4. **A vertical slice** through the booking-adjacent stack — pick **`workflows/`** (already has triggers/durability; needs an agent step type that `ai/` provides). Port `features/webhooks` + `features/tasker` together; both APIs route to it.
5. **`availability/` then `bookings/`** — the hardest cores; only attempt after the seam is proven and the audit + authorization are solid. These are where fidelity risk concentrates.
6. **`integrations/` app-store** — port `app-store-cli` first, regenerate adapters (don't hand-port). Most calendar/video/CRM adapters share a template.
7. **`events/`, `organizations/`, `billing/`, `communication/`** — parallelize by team as capacity allows; lowest fidelity risk among the lot.

Two implicits carried throughout, both confirmed by the dependency data:
- **`packages/platform/libraries` shrinks to OpenAPI** as features move; do NOT port it as a Python "package" — it's a shimming artifact, not a real module.
- **33 app-store adapters reach `packages/prisma` directly**, so per-domain schema changes must be reflected in regenerated adapters, not patched in by hand.

## 9. Things this dependency map *does not* capture (to verify before committing)

- **Runtime-only / path-alias imports:** tRPC routers and `features` often import each other and `prisma` via tsconfig path aliases (`@calcom/...`), *not* via `package.json`. The edges shown here are the declared ones; a porting effort will discover more intra-`features` imports while reading.
- **App-store adapter → adapter imports:** e.g. `stripepayment → app-store` (aggregate) and `→ features`. Each adapter is small; read what it actually imports before reimplementing.
- **`packages/emails → packages/sms`:** verify before treating them as one.
- **Circular `(features ↔ trpc)`:** `features` declares `@calcom/trpc` (for client-side hooks and shared procedures) while `trpc/server` routers import features. Watch for a runtime resolve cycle when porting to two separate services — split internal-vs-shared.
