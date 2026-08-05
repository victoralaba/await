# Platform Map (excluding python/)

A map of the existing TypeScript platform — what lives where, and how it relates to the domain boundaries defined in `python/domain/*`. This is the *current state*; the `python/` rewrite is the target state. Read this to know which TS surface a Python domain is porting from.

## Top level

```
.
├── apps/                      # 3 deployable applications
├── packages/                  # 21 workspace packages (shared code)
├── agents/                     # AI agent development guide (engineering rules, not runtime)
├── specs/                      # Spec-driven development specs
├── deploy/                     # Deployment configs (codespaces)
├── scripts/                    # DB.sql helpers, seeders, deploy/staging shell
├── example-apps/               # Example embed/consumer apps
├── docs/                       # Marketing/docs site content
├── .github/workflows/          # 50 CI workflows
├── Dockerfile, docker-compose.yml, app.json, Procfile
├── turbo.json, package.json, yarn.lock, biome.json
├── *.config.ts/json            # i18n, playwright, vitest, checkly, lint-staged
└── *.md                        # AGENTS, README, SECURITY, PERMISSIONS, CONTRIBUTING, SPEC-WORKFLOW
```

## apps/ — the deployables

### apps/web — main Next.js app (the bulk of the product)
The user-facing application. Mixes App Router (`app/`) and Pages Router (`pages/`), server components, server actions, tRPC.

- `app/` — App Router routes; booking-page wrappers, `_trpc`, `api/`, `reschedule/`, providers, error handling.
- `pages/` — legacy Pages Router (`_app`, `_document`, `api/`, `router/`).
- `modules/` — **feature modules consumed by the web app** (one level above the shared `packages/features`): `api-keys`, `apps`, `auth`, `availability`, `blocklist`, `booking-audit`, `bookings`, `calendar-view`, `calendars`, `connect-and-join`, `d`, `data-table`, `embed`, `event-types`, `feature-flags`, `filters`, `form-builder`, `formbricks`, `getting-started`, `maintenance`, `more`, `notifications`, `onboarding`, `schedules`, `settings`, `shell`, `timezone`, `troubleshooter`, `upgrade`, `users`, `videos`, `webhooks`.
  - These are the web-tier orchestrators; they call into `packages/trpc` and `packages/features`.
- `components/` — presentational + domain components (`apps`, `auth`, `booking`, `dialog`, `eventtype`, `integrations`, `layouts`, `schemas`, `security`, `settings`, `setup`, `ui`).
- `lib/` — web-tier utilities: `apps/`, `booking/`, `config/`, `core/`, `hooks/`, `d/` (deployment/DSync?), `daily-webhook`, `csp`, `buildNonce`, `handleOrgRedirect`, app-providers.
- `playwright/` — E2E tests.
- Mapping to Python domains: **every business module here is a UI/orchestration consumer** of a domain in `python/domain/`. The web app stays in TS in the strangler-fig plan; only the *backend logic* it calls migrates to Python.

### apps/api — the legacy API entry
- `index.js` + `v2/` — a thin entry hosting the **platform API v2** (NestJS). See `apps/api/v2/`.

### apps/api/v2 — Platform API (NestJS) — → `platform` domain
The typed, OAuth-scoped public API external systems use. This is the most directly portable-to-Python surface because it already speaks a typed REST contract (not tRPC).

- `src/modules/` — `api-keys`, `apps`, `atoms` (SCIM atoms), `auth`, `booking-seat`, `cal-unified-calendars`, `conferencing`, `credentials`, `deployments`, `destination-calendars`, `email`, `event-types`, `jwt`, `kysely`, `memberships`, `oauth-clients`, `organizations`, `ooo`, `prisma`, `profiles`, `redis`, `selected-calendars`, `slots`, `stripe`, `teams`, `timezones`, `tokens`, `users`, `verified-resources`, `webhooks`.
- `src/platform/` — `bookings`, `calendars`, `event-types`, `event-types-private-links`, `gcal`, `me`, `schedules`, `provider`, `platform-endpoints-module.ts`.
- `src/{config,filters,middleware,swagger,instrument,bootstrap,main,env}`.
- **Mapping**: this entire surface → `python/domain/platform/` (public platform API) + the relevant business domains it delegates to. Backward-compat shims required during migration.

### apps/docs — documentation site (Next.js + MDX)
- `app/`, `content/`, `fonts/`, `mdx-components.ts`, `next.config.mjs`. Not business logic; no Python port.

## packages/ — the shared code (21 packages)

### Business logic & features

#### packages/features — the cross-cutting feature layer (~72 modules, ~166k LOC)
The single biggest source of business logic. Each module is per-feature; the tRPC routers and the web modules both consume these. **This is the primary source the Python domains port from.**

Grouped by Python domain (mapping shown — see each domain's `AGENTS.md` for the originating files):

- **identity**: `auth`, `oauth`, `membership`, `users`, `profile`
- **organizations**: `membership` (edge), `onboarding`, `apps` (org-apps overlap)
- **events**: `eventtypes`, `host`, `eventTypeTranslation`, `hashed-link` (links)
- **availability**: `availability`, `schedules`, `slots`, `holidays`, `ooo`, `travelSchedule`, `selectedCalendar`, `busyTimes`, `selectedSlots`, `timezone`, `cityTimezones`
- **bookings**: `bookings`, `bookingReference`, `booking-audit`, `bookingReport`, `CalendarEventBuilder`, `conferencing`, `assignment-reason`, `noShow`, `handleMarkNoShow`, `links`, `apps` (booking overlap)
- **integrations**: `apps`, `credentials`, `selectedCalendar`, `calendars`, `conferencing`, `crmManager`, `calVideoSettings`, `calendar-subscription`, `oauth`
- **workflows**: `webhooks`, `trigger.config.ts`, `form-builder`, `form`, `filters`, `tasker`, `data-table`
- **billing**: `credits`, `payments` (overlap)
- **platform**: `deployment`, `feedback`, `filters` (segments), `data-table`, `troubleshooter`, `api-keys-legacy`, `flags`, `feature-opt-in`, `bot-detection`, `watchlist`, `bookingReport` (overlap), `assignment-reason` (overlap)
- **communication**: `notifications`, `translation`, `eventTypeTranslation` (overlap)
- cross-cutting: `cache`, `redis`, `di` (dependency injection), `components`, `embed`, `video-call-guest`, `blocklist`, `cache`, `creds`

#### packages/trpc — the tRPC API layer (~25.5k LOC)
- `server/` — server routers. `routers/viewer/{admin,apiKeys,apps,auth,availability,bookings,calVideo,calendars,credentials,deploymentSetup,eventTypes,feedback,filterSegments,googleWorkspace,holidays,i18n,me,oAuth,ooo,payments,slots,travelSchedules,users,webhook}` + `routers/{features,loggedInViewer,publicViewer}`.
- The **viewer routers are the administrative/backend API** the web app calls — most map 1:1 to a Python domain's service API.
- `react/`, `components/` — client-side tRPC bindings + UI helpers.
- **Mapping**: routers → Python domain service APIs; client bindings stay in TS (frontend).

#### packages/app-store — the integrations (~152 adapters) — → `integrations/`
- 152 adapters (calendars, video, CRM, payments, analytics, AI, automation bridges).
- `*.generated.ts` produced by `app-store-cli` — **never hand-edit**.
- `packages/app-store-cli/` — the generator (port the generator; regenerate adapters, don't port by hand).
- **Mapping** in `python/domain/integrations/AGENTS.md`.

#### packages/platform — platform-internal lib (NestJS-adjacent)
- Shared by `apps/api/v2`. Helpers the platform API uses. → `platform` domain.

### Infrastructure & support packages

#### packages/prisma — the schema & migrations — → every domain (data models)
- `schema.prisma` — 2,851 lines, ~140 models/enums. **The single source of truth for data**; each Python domain owns the subset of models its `AGENTS.md` lists.
- `migrations/` — 596 historical migrations. Not ported line-by-line; the Python migration strategy (Alembic/Atlas) starts from a clean snapshot and brings live DBs forward — see `python/AGENTS.md`.
- `zod-utils.ts` — metadata schema helpers (used by specs like `cancellation-reason-requirement`).

#### packages/lib — general utilities (the kitchen sink)
- Big grab-bag: `CalendarService`, `CalEventParser`, `CloseCom`, `Sendgrid`, `availability.ts`, `bookings/`, `crmManager/`, `crypto`, `checkRateLimitAndThrowError`, `connectedCalendar`, `cookie`, `dateTimeFormatter`, `LinkBuilder`, `WebAppURL`, `OgImages`, `apps/`, `auth/`, `browser/`, `builders/`, `components/`, `hooks`.
- **Mapping**: utilities split across Python domains by responsibility (crypto/cookie → `identity`, calendar service → `integrations`, rate-limit → `platform`).

#### packages/types — TypeScript type definitions
- `App`, `Calendar`, `Booking`, `Webhook`, `AnalyticsService`, `BufferedBusyTime`, etc. (`.d.ts`).
- **Mapping**: these become Pydantic schemas inside each Python domain. TS types stay for the frontend.

#### packages/ui — shared UI component library
- `components/`, `styles`, `classNames`. Design-system layer.
- Imported **directly from source** (`@calcom/ui/components/button`), **never barrel** (per AGENTS.md rule). Stays in TS.

#### packages/coss-ui — shadcn/radix component migration
- `src/`, migration guides. Design-system migration in progress. Stays in TS.

#### packages/emails — email rendering & sending → `communication/`
- `email-manager`, `email-types`, `auth-email-service`, `billing-email-service`, `daily-video-emails`. Stays partly in TS for templating; sending orchestration → Python `communication/`.

#### packages/sms — SMS sending → `communication/`
- `sms-manager`, `attendee/`. Mirror of emails.

#### packages/i18n — internationalization → `communication/`
- `locales/` (incl. `locales/en/common.json` — canonical English strings; add all UI strings here per AGENTS.md), `server.ts`, `next-i18next.config.js`.

#### packages/embeds — embeddable booking widgets
- `embed-core`, `embed-react`, `embed-snippet`, lifecycle/protocol docs. **Frontend-only**; no Python port (embeds talk to APIs).

#### packages/dayjs — date/time library wrapper
- `index`, `locales`, `plugins`. Date-fns/native preferred where tz-awareness isn't needed (AGENTS.md). Stays in TS frontend; backend uses Python date utilities.

#### packages/kysely — SQL query builder
- `index`, `utils`. Used for raw/complex SQL beyond Prisma. Where it backs a Python domain, replaced by SQLAlchemy/Alembic equivalents.

#### packages/testing — test helpers
- `performance/`, `scripts/`, `src/`. Used by Vitest/Playwright.

#### packages/config — shared config
- `theme/`. Tailwind/theme tokens. Frontend.

#### packages/debugging — debug components
- `components/`. Dev aids. Frontend.

#### packages/app-store-cli — the app generator — → `integrations/`
- `src/`. Generates `packages/app-store/*.generated.ts`. **Porting strategy**: port this CLI, regenerate adapters (don't hand-encode 152 adapters).

#### packages/tsconfig — shared TS configs
- Build/dev configs consumed by all packages. Frontend build infra.

## agents/ — engineering rules (NOT runtime AI)
- `README.md`, `commands.md`, `knowledge-base.md`, `rules/`, `skills/`.
- These are **agent-development guidelines for engineers/AI coding assistants**, not runtime agent/LLM infrastructure. The runtime agentic platform lives in `python/domain/ai/` (net-new).
- Note: the repo's `AGENTS.md` and the `.claude/`, `.cursor/`, `.opencode/` configs are all *engineering* agent configs. None of them are product-runtime AI.

## specs/ — spec-driven development
- `_templates/`, `cancellation-reason-requirement/` (active spec).
- Specs drive features; the cancellation-reason-requirement spec is what `python/domain/events/AGENTS.md` references.

## deploy/ & scripts/ & infra
- `deploy/codespaces/` — dev-container configs.
- `scripts/` — DB helper `.sql` (`auto-grant`, `connection-activity`, `find-email-case-insensitive-duplicates`, `get-table-storage-sizes`), seeders (`seed.ts`, `seed-app-store.ts`, `seed-booking-audit.ts`, `seed-huge-event-types.ts`, `seed-performance-testing.ts`), `reassign-attributes.ts`, `pull-coss-ui-components.ts`, deploy/staging shell (`staging-deploy.sh`, `vercel.sh`, `start.sh`, `wait-for-it.sh`).
- `Dockerfile`, `docker-compose.yml`, `app.json`, `Procfile` — container/Heroku/Vercel deploy.
- `.github/workflows/` — 50 CI workflows (build, test, e2e, app-store, i18n checks, etc.).

## Config & tooling (root files)
- `turbo.json` — monorepo task orchestration (build/lint/test/dev per package).
- `package.json`, `yarn.lock` — Yarn workspace + dependencies.
- `biome.json`, `biome-staged.json`, `lint-staged.config.mjs` — Biome lint/format; AGENTS.md mandates `yarn biome check --write .`.
- `vitest.config.mts`, `vitest.workspace.ts`, `setupVitest.ts`, `vitest-mocks/` — Vitest unit testing.
- `playwright.config.ts` — E2E config.
- `checkly.config.ts` — monitoring checks.
- `i18n.json`, `i18n.lock`, `i18n-unused.config.js` — i18n tooling (locks/unused-key detection).
- `setupVitest.ts` — Vitest global setup.

## Domain → TS-source reference (porting cheat sheet)

| Python domain | Primary TS sources to port from |
|---|---|
| `identity/` | `packages/features/{auth,oauth,membership,users,profile}`, `routers/viewer/{auth,oAuth,me,users}`, `apps/api/v2/src/modules/{auth,jwt,oauth-clients,tokens}` |
| `organizations/` | `packages/features/{membership,onboarding,apps}`, `apps/api/v2/src/modules/{organizations,teams,memberships,profiles}` |
| `events/` | `packages/features/{eventtypes,host,eventTypeTranslation,hashed-link,links}`, `routers/viewer/eventTypes`, `apps/api/v2/src/modules/event-types` |
| `availability/` | `packages/features/{availability,schedules,slots,holidays,ooo,travelSchedule,selectedCalendar,busyTimes,selectedSlots,timezone,cityTimezones}`, `routers/viewer/{availability,slots,holidays,ooo,travelSchedules}` |
| `bookings/` | `packages/features/{bookings,bookingReference,booking-audit,bookingReport,CalendarEventBuilder,conferencing,assignment-reason,noShow,handleMarkNoShow}`, `routers/viewer/bookings`, `apps/api/v2/src/modules/{booking-seat,bookings}` |
| `integrations/` | `packages/app-store/*`, `packages/app-store-cli/`, `packages/features/{apps,credentials,selectedCalendar,calendars,conferencing,crmManager,calVideoSettings,calendar-subscription,oauth}`, `routers/viewer/{apps,calendars,calVideo,credentials}` |
| `workflows/` | `packages/features/{webhooks,form-builder,form,filters,tasker,data-table}`, `routers/viewer/webhook`, `packages/features/ee/workflows/lib/constants.ts` |
| `billing/` | `packages/features/{credits,payments}`, `routers/viewer/payments`, `apps/api/v2/src/modules/stripe` |
| `platform/` | `apps/api/v2/*`, `packages/platform/`, `packages/features/{deployment,feedback,filters,data-table,troubleshooter,api-keys-legacy,flags,feature-opt-in,bot-detection,watchlist}`, `routers/viewer/{apiKeys,feedback,filterSegments,deploymentSetup,admin}` |
| `communication/` | `packages/{emails,sms,i18n}`, `packages/features/{notifications,translation,eventTypeTranslation}` |
| `ai/` | **net-new** — only `agents/` engineering rules exist in TS; no runtime AI source to port. |

## The three-layer mental model (what you're actually recreating)

A recurring misunderstanding is worth clearing up here: the Python rewrite is **not** just `apps/api/`. `apps/api/v2` is the public REST storefront — it's only ~15–20% of the backend. Most of the logic the rewrite must reproduce lives in `packages/features` and `packages/trpc/server`. Three layers, top to bottom:

```
┌──────────────────────────────────────────────────────────────────────┐
│ FRONTEND  (TS — stays; not ported)                                   │
│   apps/web, apps/docs, packages/ui, packages/coss-ui,                │
│   packages/embeds, packages/debugging, packages/config,               │
│   packages/trpc/react (+components), all root configs                  │
└───────────────────────────┬──────────────────────────────────────────┘
                            │ talks to two API contracts (below)
                            ▼
┌──────────────────────────────────────────────────────────────────────┐
│ APIs  (TS — port both)                                                │
│   • apps/api/v2  ........ Public, OAuth-scoped REST API (platform API)│
│   • packages/trpc/server  ... Internal API the web app calls           │
│   These are two distinct contracts, not one. Porting one and not the  │
│   other means the web app keeps needing its tRPC backend.             │
└───────────────────────────┬──────────────────────────────────────────┘
                            │ both delegate to backend logic (below)
                            ▼
┌──────────────────────────────────────────────────────────────────────┐
│ BACKEND LOGIC  (TS — port; this is the bulk of the rewrite)           │
│   • packages/features        ~166k LOC, ~72 modules — the engine room │
│   • packages/app-store (+cli)  152 integration adapters + generator    │
│   • packages/lib              backend utilities (calendar/ratelimit…) │
│   • packages/platform         shared by apps/api/v2 (re-export shim)  │
│   • packages/emails / sms     send orchestration                      │
└───────────────────────────┬──────────────────────────────────────────┘
                            │ persists to:
                            ▼
┌──────────────────────────────────────────────────────────────────────┐
│ DATA  (TS — port)                                                     │
│   packages/prisma — schema.prisma (140 models) + 596 migrations       │
│   Split per Python domain; each domain owns its subset of models.    │
└──────────────────────────────────────────────────────────────────────┘
```

### Layer 1 — Frontend (stays TypeScript)

`apps/web`, `apps/docs`, `packages/ui`, `packages/coss-ui`, `packages/embeds`, `packages/debugging`, `packages/config`, `packages/trpc/react`, `packages/trpc/components`, all root configs (turbo, biome, vitest, playwright, i18n), `packages/dayjs` (frontend). The frontend talks to *contracts*: tRPC today, OpenAPI/REST over Python services as each domain extracts. It doesn't (and shouldn't) care which language serves it.

### Layer 2 — APIs (port both)

Two distinct API contracts:

- **`apps/api/v2`** — the public OAuth-scoped REST platform API (NestJS). The "storefront." Easiest to port first because it's already explicit REST/OpenAPI. → `python/domain/platform/`.
- **`packages/trpc/server`** — the internal tRPC API the web app calls (the `viewer/*` routers, ~25.5k LOC). **Distinct from `apps/api/v2`** — different transport, different scope, different consumer. If you port only `apps/api/v2`, the web app still needs tRPC; you'd be running two backends. The `viewer/*` routers map roughly 1:1 to Python domain *service APIs* (each `AGENTS.md` lists its router).

Routers → Python domain service APIs; tRPC client bindings stay in TS for as long as the web app needs them.

### Layer 3 — Backend logic (port — the bulk of the rewrite)

The engine room — and the part that *isn't* `apps/api/`:

- **`packages/features`** — ~166k LOC, ~72 modules. Booking engine, availability resolver, round-robin allocation, calendar sync, billing ledger, workflows. **The biggest piece.** Both APIs above call into it. Without porting it, the new Python API has nothing behind it.
- **`packages/app-store` + `packages/app-store-cli`** — 152 server-side adapters + the generator (port the CLI; regenerate adapters — never hand-port the `*.generated.ts`). Holds credentials, syncs calendars, runs server-side. → `integrations/`.
- **`packages/lib`** — backend utilities (`CalendarService`, rate-limit, crypto, CRM manager, etc.). Splits by responsibility across Python domains.
- **`packages/platform/*`** — `libraries/enums/types/constants/utils/atoms`. The `libraries` package is a **re-export shim** `apps/api/v2` uses to reach `packages/features` (its tsconfig lacks path mappings — see AGENTS.md "API v2 Imports"). When features moves to Python, this shim thins to OpenAPI calls.
- **`packages/emails` / `packages/sms`** — server-side send orchestration. → `communication/`. Templates may stay TS-rendered initially; orchestration migrates.

### Layer 4 — Data (port)

- **`packages/prisma`** — `schema.prisma` (~140 models) + 596 migrations. The single source of truth for data; each Python domain owns the subset its `AGENTS.md` lists. Migrations aren't ported line-by-line — the Python strategy (Alembic/Atlas) starts from a clean snapshot and brings live DBs forward (see `python/AGENTS.md`).

### Summary: what stays TS vs what migrates

**Stays TS — frontend:** `apps/web`, `apps/docs`, `packages/ui`, `packages/coss-ui`, `packages/embeds`, `packages/debugging`, `packages/config`, `packages/tsconfig`, `packages/trpc/react` (+components), `packages/dayjs`, all root configs.

**Migrates — backend:** `apps/api/v2`, `packages/trpc/server`, `packages/features`, `packages/app-store` (+cli), `packages/lib`, `packages/platform`, `packages/emails`/`sms` (orchestration), `packages/prisma` (schema + migration safety).

The seam that makes this safe: **everything the frontend calls is a contract** (tRPC today; OpenAPI/REST over Python services tomorrow), so the frontend doesn't care which language serves it — only that the contract holds.
