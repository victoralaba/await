# What we need from `apps/api/v2/src` — exhaustive inventory

> **Greenfield note:** There are no existing users. Ignore all versioning in this directory — the `2024-04-15` / `2024-06-11` / `2024-06-14` / `2024-08-13` / `2024-09-04` folders and the `X-Cal-Platform-Version` header are an artifact of the origin, not a contract to preserve. Read each versioned folder as a *snapshot of the capability at a point in time* and port only the **latest** shape (typically the highest date) as the single current contract. The "reproduce exactly" guidance below refers to behavioral fidelity for the *current* shape (status codes, auth, error bodies, OAuth2 conformance, pagination shape) — **not** to keeping old API versions alive.

This is the complete surface of the **NestJS public platform API** (`apps/api/v2`). It is the cleanest, most directly portable-to-Python backend surface in the codebase because it already speaks typed REST + OpenAPI, versioned resources, OAuth2, scoped tokens, and per-resource PBAC/permissions/roles guards.

**Scope:** 583 TypeScript files across ~42 NestJS modules, organized in three tiers:
- **Root wiring** — the framework bootstrap, app module, middleware, filters, instrumentation.
- **`modules/`** — domain-shared modules (repositories, services, guards, OAuth) used by the versioned resources below.
- **`platform/`** — the actual, customer-facing versioned REST resources (bookings, event-types, schedules, calendars, me, provider, gcal, event-types-private-links).

The whole thing is a **module-per-resource** NestJS app with **date-stamped API versions**. That shape maps almost 1:1 to a FastAPI app with `APIRouter` per resource and a custom header-version extractor.

## API contract mechanics (preserve these exactly)

Captured from `bootstrap.ts` and `app.module.ts`:

- **Versioning** — `VersioningType.CUSTOM`; the version is read from the **`X-Cal-Platform-Version` (`CAL_API_VERSION_HEADER`)** header. `API_VERSIONS` enum defines allowed versions; missing/invalid defaults to `VERSION_2024_04_15`. Versions in the tree today: `2024-04-15`, `2024-06-11`, `2024-06-14`, `2024-08-13`, `2024-09-04`.
- **Auth headers** — `X-Cal-Client-Id` (`X_CAL_CLIENT_ID`), `X-Cal-Secret-Key` (`X_CAL_SECRET_KEY`), `X-Cal-Platform-Embed` (`X_CAL_PLATFORM_EMBED`).
- **Middleware chain** — `RedirectsMiddleware`, `RewriterMiddleware`, `JsonBodyMiddleware`/`RawBodyMiddleware`/`UrlencodedBodyMiddleware` (body parsing, raw needed for webhook sigs), `RequestIdMiddleware` + `RequestIdInterceptor` (request id end-to-end).
- **Exception filters** (built into `bootstrap.ts`) — `HttpExceptionFilter`, `PrismaExceptionFilter`, `ZodExceptionFilter`, `CalendarServiceExceptionFilter`, `TRPCExceptionFilter`. These define the *error-shape contract* external clients depend on; reproduce the HTTP status + body shape exactly.
- **Throttler** — `CustomThrottlerGuard` (in `lib/throttler-guard.ts`) backed by Redis. Notes: there's a dummy throttler entry so the guard fires; the real limits live in `lib/endpoint-throttler-decorator.ts` per-endpoint.
- **Observability** — `instrument.ts` (Sentry), `lib/logger.ts` + `lib/logger.bridge.ts`, `middleware/app.logger.middleware.ts`.
- **Helmet + cookieParser** — security middleware in bootstrap. Reproduce in FastAPI via `secure` header middleware + cookie middleware.
- **Swagger generation** — `swagger/` (copy-swagger-module, generate-swagger, generate-swagger-script). The OpenAPI artifact is itself a customer-facing surface — external SDKs are generated from it. Treat the generated OpenAPI as a contract.

## Root (wiring) — files at `src/`

| File | What it is | What you need from it |
|---|---|---|
| `main.ts` | Entry; calls `bootstrap`. | The `listen`/port binding pattern. |
| `bootstrap.ts` | App factory: helmet, cookieParser, versioning+, CORS, swagger, sentry, versioningn extractor, guards registration. | **The platform contract**: version header, security middleware, exception filter order, OpenAPI generation. Reproduce in FastAPI `main`. |
| `app.module.ts` | Root module: Sentry, Config, Redis, BullMQ, Throttler, Prisma, Endpoints, Auth, Jwt, VercelWebhook. | The composition order + which cross-cutting concerns are global (Sentry, throttler, request id). |
| `app.controller.ts` | Root health/routes ctrl. | Healthcheck route contract. |
| `app.e2e-spec.ts` | App-level e2e. | The integration test scaffold. Port the e2e shape. |
| `instrument.ts` | Sentry init. | Sentry DSN/source map config; port as OpenTelemetry setup. |
| `env.ts` | Env var loader/validator. | The **full env-var contract** for the platform API. Port as Pydantic `Settings`. |
| `vercel-webhook.controller.ts` + `vercel-webhook.guard.ts` + `.e2e-spec.ts` | Vercel deploy hook. | Out of business scope; reproduce only if you keep Vercel. |
| `config/app.ts`, `config/type.ts` | Typed config. | The config schema; port as Pydantic settings. |
| `filters/*.ts` (5 filters) | Exception → HTTP body mappers. | **Reproduce each filter's status-code + body-shape exactly**. They are the error contract. |
| `middleware/*.ts` | Redirects, rewrites, body parsers (json/raw/urlencoded), request-id middleware + interceptor, logger. | Re-implement as FastAPI middleware/dependency. `RawBodyMiddleware` matters for webhook HMAC — required for OAuth2 + webhooks. |
| `swagger/*.ts` | Swagger/OpenAPI gen. | The OpenAPI artifact = the SDK contract. Port the generation; keep endpoints/versions identical. |

## `lib/` — shared platform-API framework code

This is the rest of the "framework" used by the resources — guards, repositories base, services, helpers. **Most of this is portable infrastructure, not domain logic.**

### Guards & auth
| Path | Use |
|---|---|
| `lib/throttler-guard.ts` | `CustomThrottlerGuard` — per-IP/per-key + custom per-endpoint limits (via `endpoint-throttler-decorator.ts`). Reproduce as a FastAPI rate-limit dep. |
| `lib/enums/auth-methods.ts` | Auth-method enum (the platform allows multiple auth paths: api-key, next-auth, oauth2). |
| `lib/extract-user-context.ts` | Resolves the authenticated user/platform context from request. This is the *current-user resolver* — central to authz. Port as a FastAPI dependency. |
| `lib/api-key/index.ts` | API key parse/validate. |
| `lib/pagination/pagination.ts` (+spec) | The **pagination contract** (cursor or page; shape). External clients depend on this shape — reproduce exactly. |
| `lib/response/response.dto.ts` | The standard response envelope DTO. Reproduce as a Pydantic `BaseModel`. |
| `lib/safe-parse/safe-parse.ts` + `default-responses-booking.ts` | Safe parsing helpers for webhook payloads. Port for webhook handlers. |
| `lib/inputs/capitalize-timezone.ts` (+spec) | Timezone input normalization. |
| `lib/is-origin-allowed/*` (+spec) | **CORS origin check** — security-critical. Reproduce verbatim; this is the cross-origin guard. |
| `lib/filterReqHeaders.ts` | Header allow-list for upstream calls. |
| `lib/logger.ts` + `lib/logger.bridge.ts` | Logger interface + a pino/winston bridge. |
| `lib/docs/headers.ts` | Reusable Swagger header decorators (auth headers). |
| `lib/api-versions.ts` | The version mapping → enum/table. |
| `lib/atoms/decorators/for-atom.decorator.ts` | NestJS decorator for the /atoms endpoints (SCIM atoms — see modules/atoms). |
| `lib/passport/strategies/types.ts` | Passport strategy types. |
| `lib/modules/*.module.ts` (`available-slots`, `booking-attendees`, `booking-cancel`, `booking-event-handler`, `calendars-tasker`, `oauth`, `recurring-booking`, `regular-booking` + `regular-booking.tokens`) | **Cross-resource booking orchestration modules** — they wire the booking-related services together for the public booking endpoints. These are the *public-API booking engine adapters*. They call into `packages/features` (via the platform-libraries shim). Port them as Python orchestration services in `domain/bookings/` *and* `domain/availability/` (available-slots → availability; booking flows → bookings). |

### Repositories (`lib/repositories/`)
**Persistence adapters** — one per Prisma model the platform API reads/writes directly. The pattern to preserve: each repository wraps Prisma for a single model; the **interface** (find/save/delete shapes) is what services depend on. Port the *interface contracts*; replace Prisma with SQLAlchemy in Python.

Files: `prisma-access-code`, `prisma-booking-attendee`, `prisma-booking-reference`, `prisma-booking`, `prisma-event-type`, `prisma-features`, `prisma-holiday`, `prisma-host`, `prisma-membership`, `prisma-oauth-client`, `prisma-ooo`, `prisma-profile`, `prisma-schedule`, `prisma-selected-slot`, `prisma-team`, `prisma-user`. → distributed across Python domains per `python/domain/*/AGENTS.md`.

### Services (`lib/services/`)
The actual public-API-side business logic (most heavy work delegated to `packages/features`). **Sort by domain:**

- **Bookings**: `regular-booking.service`, `recurring-booking.service`, `booking-cancel.service`, `booking-attendees.service`, `booking-attendees-remove.service`, `booking-event-handler.service`, `booking-emails-sms-service`, `no-slots-notification.service`, `check-booking-limits.service`, `check-booking-and-duration-limits.service`, `tasker.service` (and the `tasker/` subfolder, see below). → `domain/bookings/`.
  - `tasker/` — `booking-emails-sms-{sync,task,tasker,trigger-tasker}` + `calendars-{sync-tasker,task,tasker,trigger-tasker}`. **Background job definitions** for post-booking email/SMS dispatch + calendar sync. Port to ARQ/Celery tasks in `bookings` + `integrations`.
- **Availability**: `available-slots.service`, `busy-times.service`, `user-availability.service`. → `domain/availability/`.
- **Authn**: `oauth.service`. → `domain/identity/`.
- **Misc**: `hashed-link.service`, `lucky-user.service` (round-robin pick), `qualified-hosts.service` (which hosts can take an ET). → `domain/bookings/` (lucky-user/qualified-hosts are RR-allocation helpers).

### Other lib
- `lib/roles/constants.ts` — Role constants used by guards.
- `lib/modules/` listed above (orchestration modules).

## `modules/` — shared modules + repositories

~30 NestJS modules. Most are thin: repository + service + (sometimes) controller. They are the **building blocks the versioned `platform/` resources compose**.

### Identity & access (→ `domain/identity/`)
- `auth/` — **the auth subsystem**. This is the most security-critical module set.
  - `guards/api-auth/api-auth.guard.ts` + `api-auth.strategy.ts` (+spec) — the **`X-Cal-Client-Id` + `X-Cal-Secret-Key` auth decision**. Reproduce in FastAPI as a unified auth dependency.
  - `guards/next-auth/next-auth.guard.ts` + `next-auth.strategy.ts` — **NextAuth session validation** for the platform API. You will need to validate NextAuth cookies until identity migrates; do this carefully.
  - `guards/optional-api-auth/` — optional-auth variant.
  - `guards/or-guard/` (+spec) — composition guard (any of X). Useful pattern for "api-key OR oauth2 OR session".
  - `guards/pbac/` (+spec) — **PBAC guard** (policy-based access control). This is the policy engine of the platform API — the ancestor of your zero-trust agent policy. Read carefully.
  - `guards/permissions/` (+spec) — permission-flag guard.
  - `guards/roles/` — role-guard + membership-roles-guard.
  - `decorators/` — `get-user`, `get-org`, `get-org-id`, `get-team`, `get-membership`, `get-optional-user`, `get-auth-methods`, `pbac`, `permissions`, `roles`, `membership-roles`, `api-auth-guard-only-allow`. **These are your authz data extraction points** — Port each as a FastAPI `Depends` returning the resolved entity.
  - `oauth2/` — the **OAuth2 server** for platform clients:
    - `controllers/oauth2.controller.ts` (+spec) and `atoms-oauth2.controller.ts` (+spec)
    - `inputs/{authorize,exchange,refresh,token.input.pipe}.ts`
    - `outputs/{oauth2-client,oauth2-tokens}.ts`
    - `filters/` — `oauth2-http-exception`, `oauth2-redirect-exception` (+filters/exceptions)
    - `services/oauth2-error.service.ts`
    - **This is the OAuth2 authorize/token endpoint set.** Reproduce in `domain/identity/` with `authlib` or `oauth2lib`. The error shapes (per `oauth2-error.service` + the redirect filter) are part of the OAuth2 spec conformance — get them byte-exact.
- `tokens/` — `tokens.module`, `tokens.repository`, `tokens.service`. **Access/refresh token storage & rotation** for OAuth2 clients. → `domain/identity/`. Token lifecycle is security-critical.
- `oauth-clients/` — `oauth-client.module`, `oauth-client.repository`. OAuth client registration. → `domain/identity/`.
- `jwt/` — `jwt.module`, `jwt.service`. JWT signing/verification. → `domain/identity/`. Verify alg/kid handling.
- `verified-resources/` — `users-verified-resources.repository`, `teams-verified-resources.repository`, module. Verified email/number provenance. → shared by `identity` + `platform` + `communication`.

### Organizations & memberships (→ `domain/organizations/`)
- `memberships/` — module + repository. Team memberships (the edge).
- `organizations/` — module.
- `profiles/` — module + repository. Per-team user profiles.
- `users/` — module + repository.
- `teams` — **(note: this directory was not in the captured file list under modules/; teams come via `packages/features` / `lib/repositories/prisma-team.repository`).** Double-check whether there's a `src/modules/teams`; if not, team reads come through `lib/repositories/prisma-team.repository` and Org/Profile modules.

### Integrations (→ `domain/integrations/`)
- `apps/` — module + repository + `services/gcal.service.ts`. The app-store install/query surface for the platform API (which apps a user has installed).
- `credentials/` — module + repository. **The credential vault interface for the platform API.** Read carefully — `credential.key` must never be exposed (platform rule).
- `cal-unified-calendars/` — **the unified Google calendar API** exposed at the platform layer. Rich: `controllers/`, `inputs/create|update|list|freebusy`, `outputs/`, `pipes/` (incl. `google-calendar-event-input.pipe` + `parse-connection-id.pipe` + fixture), `services/` (`google-calendar.service`, `unified-calendar.service`, `unified-calendars-freebusy.service` + specs). → `domain/integrations/`. Critically — this is a customer-facing "calendar in/out via REST" surface.
- `destination-calendars/` — module + repo + controller (e2e). Where bookings write to (cal). → `domain/integrations/`.
- `selected-calendars/` — module + repo. Which calendars are read for busy/free. → `domain/integrations/`.
- `conferencing/` — module + controller (e2e) + repository + services (`conferencing.service`, `google-meet.service`, `office365-video.service`, `zoom-video.service`) + outputs. → `domain/integrations/video/`. The platform-API conferencing picker.
- `apps/services/gcal.service.ts` → google calendar in `apps/` module.

### Bookings, slots, schedules (→ `domain/bookings/` + `domain/availability/`)
- `booking-seat/` — module + repository. Seat/capacity for managed event types.
- `slots/slots-2024-04-15/` (+`workers/slots.worker.module.ts`) and `slots/slots-2024-09-04/` — **versioned slot generation endpoints** backed by a BullMQ worker. → `domain/availability/`. The versioned folders indicate the slot resolver changed shape between Apr–Sep 2024 — preserve the latest (`2024-09-04`) and keep the older version returning the old shape for back-compat window.
- (Bookings, event-types, schedules *versioned* endpoints live in `platform/` — see below.)

### Billing (→ `domain/billing/` + integrations)
- `stripe/` — module + service. Stripe webhook/charge handling for the platform.

### Platform / misc (→ `domain/platform/`)
- `api-keys/` — module + repository + controller + `inputs/{create,refresh}-api-key` + `outputs/{api-key,refresh-api-key}` + service. The platform API key CRUD. → `domain/platform/` (api-keys). Show-once-then-hash rule applies.
- `atoms/` — **SCIM "atoms"** module. Secondary-emails repo + main repo, controllers (`atoms.conferencing-apps`, `atoms.event-types`, `atoms.schedules`, `atoms.verification`), inputs (verify-email-code, send-verification-email, add-verified-email, etc.), outputs, services (`conferencing-atom`, `event-types-atom`, `schedules-atom`, `verification-atom`). → Mix of `identity` (verification) + `events` (atom event types) + `availability` (atom schedules) + `integrations` (conferencing-apps). "Atoms" are a reseller/embeddable-widget API contract — preserve the surface.
- `deployments/` — module + repository + service. Deployment records for managed workspaces.
- `email/` — module + service. Email dispatch from the platform API. → `domain/communication/`.
- `endpoints.module.ts` — wires all versioned platform endpoints (`platform-endpoints-module.ts` lives in `platform/`). The "registry" — port as the FastAPI router aggregator.
- `kysely/` — `kysely.module`, `kysely-read.service`, `kysely-write.service`. **Raw SQL escape hatch** beyond Prisma. Port equivalent pattern as SQLAlchemy Core/raw-SQL helpers per domain.
- `prisma/` — `prisma.module`, `prisma-worker.module.ts`. Prisma client provider. Disappears in Python.
- `redis/` — module + service. Redis client/provider for cache + queues + throttler storage. Port as an async Redis dep shared across services.

### Webhooks (→ `domain/workflows/`)
- `webhooks/` — module + repository. Webhook subscriptions + dispatch from the platform API. See also `vercel-webhook.controller.ts` at the root.

## `platform/` — the versioned, customer-facing REST resources

This is the **actual public contract** — the endpoints in `apps/api/v2/src/platform/`. Each resource lives in versioned subfolders (e.g. `event-types_2024_04_15`, `event-types_2024_06_14`), and the framework picks the version from the `X-Cal-Platform-Version` header (see bootstrap). Versions are real, breaking-change gates — multiple coexist.

### `platform/bookings/`
- `2024-04-15/` — older booking shape. Inputs/outputs/controllers/guards/services.
- `2024-08-13/` — newer. Has: `controllers/e2e/` (multiple e2e specs incl. `update-booking-location`, `user-bookings`, `variable-length-bookings`), `guards/` (`booking-pbac.guard`, `booking-uid.guard`), `inputs/booking-references-filter`, `outputs/` (add-attendee, add-guests, booking-references, calendar-links, cancel-booking, create-booking, get-booking-attendees, mark-absent, reassign-booking, remove-attendee, reschedule-booking, update-location), `repositories/` (`booking-references`, `bookings`), `services/` (`booking-attendees`, `booking-guests`, `booking-location-calendar-sync`, `booking-location-credential`, `booking-location-integration`, `booking-location`, `booking-references`, `booking-video`, `bookings`, `cal-video`, `cal-video.output`, `errors`, `input`, `output-booking-references`, `output`).
  - **This is the entire public booking lifecycle: create, add attendees/guests, reschedule, cancel, reassign, mark-absent, update location, video integration.** → `domain/bookings/` (and `domain/integrations/` for the location-integration + video services).
- `shared/` — `platform-bookings.service.ts` — shared logic between versions.

### `platform/calendars/` (calendar integration via platform API)
- `calendars.interface.ts`, `calendars.module`, `calendars.repository`, `controllers/` (+e2e), `input/create-ics.input`, `input/create-ics.output`, `input/delete-calendar-credentials.input`, `outputs/{busy-times,connected-calendars,delete-calendar-credentials}`, `processors/calendars.processor` (BullMQ), `services/{apple-calendar, calendars-cache, calendars, gcal, ics-feed, outlook}`.
- → `domain/integrations/`. **Note the platform calendar API itself wraps 5 calendar providers** (Apple/ICS/Outlook/GCal/Airbyte → cache). The cache service is the busy-time seam.

### `platform/event-types/` (versioned)
- `event-types_2024_04_15/` — module, repository, controller (+e2e), `inputs/` (incl. `enums/`  editable/field-type/frequency/period-type/scheduling-type, `event-type-id`, `event-type-location`, `get-public-event-type-query-params`, `update-event-type`), `outputs/` (create/get/get-public/get-event-types/get-event-types-public/update/delete), `services/event-types.service`, `constants/constants.ts`.
- `event-types_2024_06_14/` — module, repository, controller (+e2e), `inputs/create-phone-call`, `outputs/+, outputs/create-phone-call`, `pipes/event-type-response.transformer`, `services/{event-types,input-event-types,output-event-types}.service`, **`transformers/api-to-internal/`** (booker-layouts, booking-fields, confirmation-policy, event-colors, future-booking-limits, interval-limits, locations, recurrence, seats), **`transformers/internal-to-api/`** (mirror), `transformed/`.
  - The **`transformers/` directories are the API<->internal shape adaptors.** Reproducing these is a large part of the public-API port. → `domain/events/`.

### `platform/event-types-private-links/`
- module + controller (+e2e) + `private-links.repository` + `services/{private-links, private-links-input, private-links-output}`.
- → `domain/events/` (hashed/instant links).

### `platform/gcal/` (Google calendar OAuth via platform API)
- module + controller (+e2e) + `outputs/{auth-url, check, save-redirect}`.
- → `domain/integrations/` (the connect-Google-calendar flow exposed at platform API).

### `platform/me/` (current user)
- module + controller (+e2e) + `outputs/{get-me, me, update-me}` + `services/me.service`.
- → `domain/identity/`-adjacent (current-user profile read/update surface).

### `platform/provider/` (OAuth token verification)
- module + controller + `outputs/{verify-access-token, verify-client}`.
- → `domain/identity/` (the introspection endpoint for the OAuth2 server).

### `platform/schedules/` (versioned)
- `schedules_2024_04_15/` — module + repo + controller (+e2e) + inputs (`create-availability`, `create-schedule`) + outputs (create, delete, get-default, get, get-list, schedule, schedule-updated, update) + `services/schedules.service`.
- `schedules_2024_06_11/` — module + repo + controller (+e2e) + `services/{input-schedules, output-schedules, schedules}`.
- → `domain/availability/` (schedule CRUD is the schedule half of availability).

## What you need — by category (the actionable distillation)

### A. Contracts you must reproduce verbatim
1. **Versioning scheme** — `X-Cal-Platform-Version` header; default `2024-04-15`; allowed versions enumerated; old versions must keep returning their original shape.
2. **Auth headers** — `X-Cal-Client-Id`, `X-Cal-Secret-Key`, `X-Cal-Platform-Embed`.
3. **OAuth2 server** — `modules/auth/oauth2/*` (authorize, token, refresh, client registration, atoms-oauth2). Exception/error shapes (the `oauth2-*` filters + error service) need to be OAuth2-spec-conformant.
4. **Pagination + response envelope** — `lib/pagination` + `lib/response/response.dto.ts`. External SDKs depend on these.
5. **Error response shape** — every file in `src/filters/` + `oauth2/filters/`. Status + body shape per error class.
6. **Generated OpenAPI** — `swagger/generate-swagger.ts`. The artifact is consumed by external SDKs; keep endpoints + schemas matching.
7. **Endpoint paths + method verbs** per versioned resource (bookings, event-types, schedules, slots, calendars, me, provider, gcal, atoms, api-keys). Each `<resource>_<date>/<controller>.ts` declares routes — enumerate and reproduce.

### B. Authz model — the security core
8. **`guards/pbac`** — the current policy engine. This is the **direct ancestor of your zero-trust agent policy.** Read it; design the Python policy engine to supersede it (per `domain/ai/AGENTS.md`) but to be a strict superset of its decisions.
9. **Guards** — api-auth, next-auth, optional-api-auth, or-guard, pbac, permissions, roles. Re-implement as FastAPI dependencies; `next-auth` validation is required until identity migrates.
10. **Decorator/dependency extraction** — `decorators/get-{user,org,org-id,team,membership,optional-user}`. These are where authz inputs come from. Port as dependencies returning resolved entities.
11. **API keys** — `modules/api-keys/*` (CRUD) + `lib/api-key` (validation) + `lib/throttler-guard` (per-key throttle). Show-key-once-then-hash.

### C. Per-resource services (the public-API-side logic; heavy work delegated to `packages/features`)
12. **`platform/bookings/2024-08-13/services/*`** — booking lifecycle (create/reschedule/cancel/add-attendee/reassign/mark-absent/update-location/video). → bookings domain.
13. **`platform/event-types/event-types_2024_06_14/transformers/*`** — API↔internal adapters (booker-layouts, booking-fields, confirmation-policy, event-colors, future-booking-limits, interval-limits, locations, recurrence, seats, requires-confirmation). → events domain; large surface.
14. **`platform/schedules/2024_06_11/services/*`** — schedule create/update IO + service. → availability domain.
15. **`modules/slots/*` workers + services** — slot generation (versioned) + the BullMQ worker. → availability domain.
16. **`platform/calendars/services/*`** (Apple, ICS, Outlook, GCal, cache + processor) — calendar platform surface. → integrations domain.
17. **`modules/cal-unified-calendars/*`** — unified Google calendar API (pipes/fixtures/services). → integrations (Google-specific).
18. **`modules/conferencing/*`** — multi-provider video picker. → integrations (video).
19. **`modules/atoms/*`** — SCIM atoms surface (verification, event-types, schedules, conferencing-apps, secondary-emails). Splits across identity/events/availability/integrations.

### D. Background work (port to async task queue)
20. **`lib/services/tasker/*`** — booking emails/SMS sync/task/trigger-tasker + calendars sync/task/tasker/trigger-tasker. Job definitions.
21. **`platform/calendars/processors/calendars.processor`** + BullMQ config in `app.module.ts` (`BullModule.forRoot(redis)`).
22. **`modules/slots/slots-2024-04-15/workers/*`** — slot worker.
Port all BullMQ jobs to **ARQ** (or Celery) under the matching domain.

### E. Infrastructure (replace, don't port logic)
23. **`modules/prisma/*`** — drop; SQLAlchemy/Alembic instead.
24. **`modules/redis/*`** — port as a shared async Redis client.
25. **`modules/kysely/*`** — replace with raw SQL helpers per domain (only where really needed).
26. **`lib/logger*`** — replace with structlog/loguru.
27. **`instrument.ts`** + `SentryModule` — port to OpenTelemetry SDK + Sentry SDK.
28. **`middleware/*`** — re-implement as FastAPI middleware; `RawBodyMiddleware` is required for webhook HMAC verification.

### F. Out of porting scope (skip unless explicitly needed)
29. `vercel-webhook.controller/*` + `vercel-webhook.guard` — deployment hook, reimplement only if you keep Vercel.
30. `app.e2e-spec.ts` — integration test fixture; not exactly portable, but you should write the equivalent Python test shape against each resource's e2e.

## How to enumerate the **endpoints** exhaustively

The *authoritative* endpoint list is the union of every `@Controller`/`@Get|@Post|@Put|@Patch|@Delete` decorator across:
- `apps/api/v2/src/platform/*/controllers/*.controller.ts`
- `apps/api/v2/src/modules/{api-keys, apps, atoms, cal-unified-calendars, conferencing, destination-calendars, webhooks, oauth-clients}/*/controller*.ts`
- `apps/api/v2/src/modules/auth/oauth2/controllers/*.controller.ts`
- `apps/api/v2/src/app.controller.ts`
- `apps/api/v2/src/vercel-webhook.controller.ts`

Recommended: write a one-off AST grep (typescript compiler API or `ast-grep`),
e.g.
```bash
rg -l '@(Get|Post|Put|Patch|Delete)\(' apps/api/v2/src --type ts \
  | xargs -I{} ts-morph-extract-routes {}
```
to get a `{path, method, version, auth, throttle, input type, output type}` table. Then vrt that table against the generated `swagger/` OpenAPI output — they must agree. Any drift between source and swagger is a *current* bug or a back-compat edge; resolve before porting.

## Piece-part-mapping (this is the actionable cheat sheet — append to `PLATFORM_MAP.md` if useful)

| Python domain | Files in `apps/api/v2/src` to read/port |
|---|---|
| `identity/` | `modules/auth/*` (esp. `guards/*`, `oauth2/*`, `decorators/*`), `modules/tokens/*`, `modules/oauth-clients/*`, `modules/jwt/*`, `modules/verified-resources/*`, `platform/me/*`, `platform/provider/*`, `lib/extract-user-context.ts`, `lib/api-key/*`, `lib/enums/auth-methods.ts`, `lib/roles/constants.ts` |
| `organizations/` | `modules/memberships/*`, `modules/organizations/*`, `modules/profiles/*`, `modules/users/*`, `modules/teams` (if present) else `lib/repositories/prisma-{team,membership,profile}.repository.ts` |
| `events/` | `platform/event-types/event-types_2024_06_14/transformers/*` (esp), `platform/event-types/event-types_2024_06_14/{services,inputs,outputs}/*`, `platform/event-types/event-types_2024_04_15/*`, `platform/event-types-private-links/*`, `modules/atoms/{controllers/atoms.event-types, services/event-types-atom, inputs/event-types-app}+module` |
| `availability/` | `modules/slots/*` (both versions incl worker), `lib/services/{available-slots,busy-times,user-availability}.service.ts`, `lib/modules/available-slots.module.ts`, `platform/schedules/schedules_2024_06_11/*`, `platform/schedules/schedules_2024_04_15/*`, `lib/repositories/prisma-{schedule,holiday,selected-slot,ooo}.repository.ts`, `modules/atoms/{controllers/atoms.schedules, services/schedules-atom, inputs/get-atom-schedules-query-params}+module` |
| `bookings/` | **`platform/bookings/2024-08-13/*`** (controllers/guards/inputs/outputs/repositories/services incl. e2e) + `platform/bookings/2024-04-15/*` + `platform/bookings/shared/platform-bookings.service.ts`, `modules/booking-seat/*`, `lib/services/{regular-booking,recurring-booking,booking-cancel,booking-attendees,booking-attendees-remove,booking-event-handler,booking-emails-sms,check-booking-limits,check-booking-and-duration-limits,hashed-link,lucky-user,qualified-hosts,no-slots-notification}.service.ts`, `lib/modules/{booking-attendees,booking-cancel,booking-event-handler,recurring-booking,regular-booking}+tokens.module.ts`, `lib/services/tasker/booking-*` (jobs), `lib/repositories/prisma-{booking,booking-reference,booking-attendee,selected-slot,host,access-code}.repository.ts`, `lib/safe-parse/*` |
| `integrations/` | `modules/cal-unified-calendars/*` (controller+pipes+services+specs+fixtures), `modules/destination-calendars/*`, `modules/selected-calendars/*`, `modules/conferencing/*` (4 video services + repository + outputs), `modules/credentials/*`, `modules/apps/*` (incl `services/gcal.service.ts`), `platform/calendars/*` (services for Apple/ICS/Outlook/GCal + cache + processor + e2e), `platform/gcal/*`, `lib/services/tasker/calendars-*` (jobs), `lib/is-origin-allowed/*` (replicate for security), `modules/atoms/{controllers/atoms.conferencing-apps, services/conferencing-atom}+module` |
| `workflows/` | `modules/webhooks/*` (module+repository), root `vercel-webhook.controller*` (skip unless needed), `lib/services/tasker.service.ts` (`lib/services/tasker.service.ts` itself, the scheduler hub) |
| `billing/` | `modules/stripe/*` (module+service), `lib/services/booking-emails-sms-service.ts` overlap, `platform/bookings/2024-08-13` payment subset |
| `platform/` (public API) | **every** `platform/*` and most of `modules/*` — this **is** the public platform API and lives here. `modules/api-keys/*`, `modules/atoms/*`, `modules/deployments/*`, `modules/email/*`, `modules/endpoints.module.ts`, `platform/platform-endpoints-module.ts`, `swagger/*` |
| `communication/` | `modules/email/email.module+service`, `lib/services/booking-emails-sms-service.ts`, `lib/services/tasker/booking-emails-sms-*`, `modules/atoms/{inputs/{send-verification-email,verify-email-code}, outputs, services/verification-atom}`, `modules/verified-resources/*` overlap |
| `ai/` | **net-new — nothing to port.** The closest existing surface is `modules/auth/guards/pbac` (policy engine ancestor) — read it before writing the new zero-trust policy in `domain/ai/`. |

## Completion — exhaustive coverage

The body above was written before a full file-list reconciliation, and it left several modules un- or under-inventoried. This section completes the picture so every file in `apps/api/v2/src` is covered. Verified against the full `find` output.

### Modules entirely missing from the body above

#### `modules/teams/` — TEAM surface (→ `domain/organizations/` + `domain/events/`)
- `teams/teams/teams.repository.ts` — team reads.
- `teams/teams/validators/ssrfSafeUrlValidator.ts` — **SSRF guard** on team/event-type URLs (security-critical; prevents server-side outbound fetches to internal addresses). Port once and reuse across events/organizations/integrations wherever URLs are fetched server-side.
- `teams/event-types/teams-event-types.repository.ts` — team-scoped event-type reads.
- `teams/event-types/services/teams-event-types.service.ts` + `services/output-team-event-types.service.ts` — service + output adapter.
- `teams/event-types/pipes/output-team-event-types-response.pipe.ts` — response transformer.

`organizations/` owns team aggregation; `events/` owns the team-event-type surface; the SSRF validator is a shared security primitive.

#### `modules/timezones/` — timezone listing (→ `domain/availability/`)
- `timezones/controllers/timezones.controller.ts` — the `/timezones` endpoint.
- `timezones/services/timezones.service.ts` — the tz catalog.
- `timezones/timezones.module.ts`.

Small leaf module; timezone reasoning lives in `availability`.

#### `modules/ooo/` — out-of-office surface (→ `domain/availability/`)
- `ooo/guards/is-user-ooo.ts` — caller-owns-OOO-entry guard.
- `ooo/inputs/ooo.input.ts`, `ooo/outputs/ooo.output.ts` — DTO shapes.
- `ooo/repositories/ooo.repository.ts` — OOO persistence.
- `ooo/services/ooo.service.ts` — OOO CRUD + auto-absence on the booking page.

Pairs with `lib/repositories/prisma-ooo.repository.ts` (already in the body) on the availability side.

### Modules listed in the body above but under-inventoried — full file lists

#### `modules/prisma/` — read/write split (→ infra; replaced by SQLAlchemy)
- `prisma.module.ts`, `prisma-worker.module.ts`, **`prisma-read.service.ts`**, **`prisma-write.service.ts`**.
- The **read/write split is real**: reads can route via a read-replica-prone path; writes go through the write service. Preserve the primary/replica split pattern in the Python data layer where adopted.

#### `modules/slots/slots-2024-09-04/` — latest slot version, full inventory (→ `domain/availability/`)
Adds **slot reservation** on top of slot generation. Per the greenfield rule, port this as the single current contract (not the older `2024-04-15`):
- `slots.module.ts`, `slots.repository.ts`.
- `controllers/slots.controller.ts` + 3 e2e (`dynamic-event-type-slots`, `reschedule-uid-slots`, `user-event-type-slots`) + shared `controllers/e2e/expected-slots.ts`.
- `outputs/{get-reserved-slot.output, get-slots.output, reserve-slot.output}`.
- `services/{slots-input.service, slots-output.service, slots.service}` (+ `slots.service.spec.ts`).

#### `modules/slots/slots-2024-04-15/` — older slot version, full inventory
- `slots.module.ts`, `slots.repository.ts`, `workers/{slots.worker.module, slots.worker}` (BullMQ worker definition), `controllers/slots.controller(t,e2)`, `services/{slots-output, slots-worker, slots}.service`.
- The BullMQ worker definition ports to an ARQ worker in `availability`.

#### `modules/users/` — full user feature surface (→ `domain/identity/`)
- `users.module.ts`, `users.repository.ts`, `services/users.service.ts`.
- `inputs/{create-managed-user, create-user, get-users, update-managed-user, update-user}.input.ts`.
- `outputs/get-users.output.ts`.
- **`validators/`** (skipped in the body): `avatarValidator.ts` (+spec), `isEmailStringOrArray.ts`, `localeValidator.ts`, `themeValidator.ts`, `timeFormatValidator.ts`, `timeZoneValidator.ts`, `weekdayValidator.ts`. Port as Pydantic `field_validator`s in `identity`/`organizations`.

#### `modules/verified-resources/` — full verified email/phone surface (→ `domain/identity/`)
- `verified-resources.module.ts`.
- `controllers/users-verified-resources.controller.ts`.
- `inputs/{request-email-verification, request-phone-verification, verify-email, verify-phone}.input.ts`.
- `outputs/{request-email-verification-output, request-phone-verification-output, verified-email, verified-phone}.output.ts`.
- `services/verified-resources.service.ts`.
- `teams-verified-resources.repository.ts`, `users-verified-resources.repository.ts`.
- Distinct from `modules/atoms/.../verification` (the embeddable *consumer*); this is the owner surface.

#### `modules/webhooks/` — full webhook surface (→ `domain/workflows/`)
The body only mentions module+repository. The full module:
- `webhooks.module.ts`, `webhooks.repository.ts`.
- `controllers/webhooks.controller.ts` (+`.e2e-spec.ts`).
- `decorators/get-webhook-decorator.ts`.
- `guards/` — `is-oauth-client-webhook-guard`, `is-user-event-type-webhook-guard`, `is-user-webhook-guard` (three ownership scopes).
- `inputs/webhook.input.ts`.
- `outputs/{event-type-webhook, oauth-client-webhook, team-webhook, user-webhook, webhook}.output.ts` — the **5 webhook-subscription scopes** (user / team / event-type / oauth-client / generic).
- `pipes/{WebhookInputPipe, WebhookOutputPipe}.ts`.
- `services/{event-type-webhooks, oauth-clients-webhooks, team-event-type-webhooks, user-webhooks, webhooks}.service.ts` — one service per scope.
- `utils/validate-webhook-url.ts` (+spec) — **SSRF-safe URL validation** on webhook subs. Pair with `teams/.../ssrfSafeUrlValidator` (same concern, two places — consolidate on port).

#### `modules/stripe/` — `utils/` added (→ `domain/billing/` + `integrations/`)
- `stripe.module.ts`, `stripe.service.ts`, `controllers/stripe.controller.ts`, `inputs/stripe.input.ts`, `outputs/stripe.output.ts`.
- **`utils/`** — `getReturnToValueFromQueryState.ts` (OAuth return-to extraction from `state`), `newStripeInstance.ts` (**per-tenant Stripe SDK instantiation**), `stripeDataSchemas.ts` (Stripe webhook payload shapes). `newStripeInstance` is the per-account SDK factory pattern to preserve.

### Files confirmed already complete (no change)
`destination-calendars`, `selected-calendars`, `credentials`, `conferencing`, `cal-unified-calendars`, `atoms` — already fully inventoried in the body above.

### Two findings worth lifting out

1. **SSRF URL validation exists in two places** (`teams/teams/validators/ssrfSafeUrlValidator.ts` and `webhooks/utils/validate-webhook-url.ts`). Port a single `security/url_allowlist.py` and reuse across `events`, `organizations`, `workflows`, `integrations`.
2. **Read/write split of the data layer is real** (`prisma-read.service` + `prisma-write.service`). Preserve primary/replica routing in Python; don't assume one client.

### Updated piece-part-mapping deltas (additions to the table in the body)
- `organizations/` → also `modules/teams/*` (+ the SSRF validator).
- `identity/` → also `modules/users/validators/*`, `modules/verified-resources/*`(full).
- `workflows/` → also `modules/webhooks/*` (full, incl. guards + pipes + scope services + `utils/validate-webhook-url`).
- `availability/` → also `modules/timezones/*`, `modules/ooo/*`.
- `billing/` → also `modules/stripe/utils/*`.

## Final accounting

- **Files:** 583 (`*.ts` + `*.json`).
- **NestJS modules:** ~42 (root wiring + shared modules + versioned platform modules).
- **API versions in play:** `2024-04-15`, `2024-06-11`, `2024-06-14`, `2024-08-13`, `2024-09-04`.
- **Owner:** This entire directory → **`domain/platform/` (the public REST contract)** in the Python target, with most *behavior* delegated to other domains per the mapping table above.
- **Migration risk:** Low fidelity-risk (it's already typed REST) but **high security-risk** — OAuth2 + PBAC + next-auth validation + token rotation + signing raw-body HMAC are all here.
- **Build order:** Bootstrap (version+headers+exception filters+swagger) → `me`/`provider`/`api-keys` (small, low risk) → `schedules`/`event-types` (the transformers are the bulk) → `bookings/2024-08-13` (the lifecycle; depends on availability+integrations Python services) → `calendars` + `gcal` + `conferencing` (provider-specific) → `oauth2` (last, because it has the most spec conformance risk).
