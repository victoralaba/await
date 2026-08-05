# `packages/features` → Domain Map & Dependency Graph

This is the **engine room** of the backend (~166k LOC, ~72 modules). It is the *current* source of the behavior each Python domain in `python/domain/` must reproduce. This doc maps every `packages/features/<module>` directory to its target Python domain, lists the module's job, and shows its **dependencies** — both the workspace packages it consumes and the other `features/` modules it imports.

> **Scope clarification:** "src" here = `packages/features/`. There is no `packages/features/src/` — modules sit at the top level. This is the backend-logic package the rewrite targets; `packages/lib`, `packages/trpc/server`, `packages/app-store`, and `apps/api/v2` are documented separately (`DEPENDENCY_MAP.md`, `API_V2_INVENTORY.md`).

> **Greenfield note:** No existing users. The version/date suffixes inherited from TS are ignored as a contract — see `python/AGENTS.md`. Map *capabilities*, not compat shims.

## Package-level dependencies (`packages/features/package.json`)

`@calcom/features` declares these workspace deps:
- `@calcom/lib` — backend utilities (calendar service, rate-limit, crypto, CRM manager)
- `@calcom/trpc` — tRPC (client + server) bindings
- `@calcom/ui` — design system (frontend; mostly used by render-helper modules)
- `@calcom/i18n` — locale catalogs
- `@calcom/dayjs` — date helpers
- `@calcom/atoms` — embeddable UI atoms (lives under `packages/platform/atoms`)
- `@calcom/testing` — test helpers

Reverse deps (who else reaches into `features`): `apps/web`, `packages/app-store` (+ stripepayment), `packages/platform/libraries` (the shim feeding `apps/api/v2`). Captured in `DEPENDENCY_MAP.md`.

## Intra-`features` dependency graph (real, from imports)

Captured by grepping `from "@calcom/features/<x>"` across each module. `A → B` means *A imports B*.

```
calendar-subscription → bookings
apps → eventtypes
oauth → (lib only)
noShow → crmManager
crmManager → tasker
url-shortener → auth, flags
onboarding → di
availability → bookings, busyTimes, di, eventtypes, holidays, ooo, redis, schedules
busyTimes → availability, bookings, calendars, di, eventtypes, schedules
schedules → auth, availability, bookings
selectedCalendar → flags
slots → di, membership, redis
hashedLink → di, membership, users
host → eventtypes, membership
membership → profile, users
profile → auth, users
users → di, membership, profile, watchlist
watchlist → auth, bookingReport, di, users
bot-detection → eventtypes, flags
auth → credentials, flags, membership, profile, users, watchlist
data-table → auth
form-builder → bookings
form → (leaf-ish)
filters → (lib)
feature-opt-in → di, flags, membership
flags → cache, di, redis
cache → di, redis
redis → di
di → assignment-reason, availability, booking-audit, bookingReport, bookings, busyTimes,
     calendars, credentials, eventTypeTranslation, eventtypes, feature-opt-in, flags,
     hashedLink, holidays, host, oauth, ooo, profile, redis, schedules, selectedSlots,
     slots, tasker, translation, users, watchlist, webhooks
credentials → apps, bookings, calendars, di, eventtypes, users, webhooks
eventTypeTranslation → di, translation
translation → eventTypeTranslation
eventtypes → bookings, di, filters, form, membership, profile, users
booking-audit → bookings, credentials, di, flags, membership, tasker, users
bookingReport → (lib)
bookingReference → (lib; repository)
assignment-reason → (lib; repository)
api-keys-legacy → redis
blocklist → (lib)
deployment → (lib)
embed → (lib)
platform-oauth-client → (lib)
troubleshooter → (lib)
settings → (lib; settings/cli / ical subscriptions)
timezone → (lib)
cityTimezones → (lib)
travelSchedule → (lib)
video-call-guest → (lib)
conferencing → (lib)
calVideoSettings → (lib)
links → (lib)
tasker → CalendarEventBuilder, booking-audit, bookings, credentials, di, eventTypeTranslation, webhooks
webhooks → CalendarEventBuilder, bookings, di, eventtypes, tasker, users
bookings → CalendarEventBuilder, auth, availability, bookingReference, calendars, conferencing,
           credentials, crmManager, data-table, di, eventtypes, flags, form-builder, hashedLink,
           host, membership, ooo, profile, schedules, tasker, users, watchlist, webhooks
```

**Two structural takeaways from the graph:**
1. **`di` is the wiring hub** — it imports 26 other modules and is re-imported by ~20. In Python, it dissolves: each domain becomes its dependency-injected module, so the `di/` folder has nothing to port (it's a NestJS-DI artifact, not logic).
2. **`bookings` is the Gravity Well™** — it imports 22 sibling modules. Port its siblings first (availability, bookingReference, calendars, conferencing, credentials, crmManager, eventtypes, host, schedules, etc.), then port bookings last. The reverse — porting bookings paradigm-first — guarantees a tangle.

## Per-module → domain map (the actionable part)

Each module's `lib/` (where present) holds the actual logic; `services/`, `repositories/`, `hooks/`, `components/`, `di/`, `Booker/` are organizational. We map the *module*, not the file, to a domain.

### `identity/` — trust root

| Module | Job | `features/*` deps |
|---|---|---|
| **auth** | Login flows, identity providers (Google/Outlook/Dub/SAML hooks), session management (`getServerSession`), verify-email, signup username validation. `lib/` has subfolders `dub`, `getServerSession`, `identityProviders`, `outlook`, `userFromSessionUtils`, `verifyCodeUnAuthenticated`, `verifyEmail`, `signup/`. | credentials, flags, membership, profile, users, watchlist |
| **api-keys-legacy** | Legacy API-key parse/validate (predates the platform OAuth/API-key story). Map onto the new `identity` scoped-token model; the "legacy" qualifier is itself a hint to supersede, not preserve. | redis |
| **oauth** | OAuth2 client helpers (`@calcom/oauth`). Subset of auth's IDP surface. | (lib only) |

→ In Python `identity/`: collapse `auth` + `oauth` + `api-keys-legacy` into the scoped-token / SSO / SCIM story described in `domain/identity/AGENTS.md`. `api-keys-legacy`'s Redis throttle is consumed; the legacy API-key scheme is *not* preserved as a format.

### `organizations/` — tenant boundary

| Module | Job | `features/*` deps |
|---|---|---|
| **membership** | The user↔team edge + roles. | profile, users |
| **onboarding** | Org onboarding state machine (`OrganizationOnboarding`). | di |
| **users** | User lifecycle (touched by both identity and organizations because users are referenced from `Membership`/`Profile`). Decide where the *interface* lives — user read-model as `identity`, but the *membership/profile* aggregation is `organizations`. | di, membership, profile, watchlist |

→ `domain/organizations/AGENTS.md`: membership edge + onboarding + per-team profile. User *read* calls go to `identity`; `organizations` consumes the identity contract.

### `events/` — the catalog

| Module | Job | `features/*` deps |
|---|---|---|
| **eventtypes** | The `EventType` aggregate: CRUD, scheduling-type handling, hosts, custom inputs, scheduling-type→booking mapping. `lib/` contains the bulk. | bookings, di, filters, form, membership, profile, users |
| **host** | `Host`/`HostGroup` per-event-type membership. | eventtypes, membership |
| **hashedLink** | Hashed/private booking links (`HashedLink`). | di, membership, users |
| **links** | URL/link utilities (slug build, short links shared across event-types/users). | (lib) |
| **form** | Routing-form core: form definition + answers → route resolution (`form` feature). | (lib-ish) |
| **form-builder** | Routing-form builder UI helper (cross-cuts with `bookings` because routing-form often emits a booking). | bookings |
| **eventTypeTranslation** | Per-locale name/description of an event type; auto-translate fields. | di, translation |

→ `domain/events/AGENTS.md`: event types, hosts, hashed links, custom inputs, translations; the cancellation-reason-requirement spec (`specs/cancellation-reason-requirement`) plugs here. (Routing-form *definition*: `form`/`form-builder` — they're edge cases; `form` could live in `events` because routing-form resolves to an event type, but it overlaps `workflows`. Choose: `events` owns the **form definition + route-to-event-type**, `workflows` owns routing-form-driven workflow triggering.)

### `availability/` — when is X free

| Module | Job | `features/*` deps |
|---|---|---|
| **availability** | Working-hours templates + slot generation entry. `lib/getUserAvailability` is the central resolver. | bookings, busyTimes, di, eventtypes, holidays, ooo, redis, schedules |
| **schedules** | `Schedule`/`Availability` day-block model + CRUD. | auth, availability, bookings |
| **slots** | Slot candidate generation worker-facing entry. | di, membership, redis |
| **busyTimes** | Calendar-busy aggregation overlay on working hours. | availability, bookings, calendars, di, eventtypes, schedules |
| **holidays** | Public-holiday cache + per-user `UserHolidaySettings`. | (lib) |
| **ooo** | Out-of-office + reason codes (`OutOfOfficeEntry`). | (lib-ish; re-exported by availability/bookings) |
| **travelSchedule** | Travel-tz windows that shift candidate slot presentation. | (lib) |
| **selectedSlots** | Pre-booking short hold on a candidate slot. | (di wiring) |
| **selectedCalendar** | Which calendars a user reads busy/free from. | flags |
| **timezone** | Base timezone resolution helpers. | (lib) |
| **cityTimezones** | City→tz lookup. | (lib) |
| **calendars** | Calendar-cache reference & `SelectedCalendar` plumbing to integration adapters (read side). | availability, di, selectedCalendar |

→ `domain/availability/AGENTS.md`. The `availability` and `busyTimes` modules form the slot resolver; `slots`/`schedules` are siblings. `selectedCalendar`/`calendars` are the *read* side of the integrations seam (read adapters → busy data); the *write* adapters live in `integrations/`.

### `bookings/` — transactional core

| Module | Job | `features/*` deps |
|---|---|---|
| **bookings** | **The big one.** Booking lifecycle, allocation (round-robin via `lucky-user`/`qualified-hosts`), reminders, participants, seats (`BookingSeat`), `BookingReference` stitching, `BookingDenormalized` projection; substructure: `Booker/` (UI store), `components/`, `hooks/`, `lib/`, `repositories/`, `services/`, `di/`. | 22 siblings — see graph |
| **bookingReference** | `BookingReference` repository: cross-links to external calendar/video/CRM IDs. | (lib/repo) |
| **calendar-subscription** | Per-booking calendar subscription (iCal feed of a booking series). | bookings, flags, selectedCalendar |
| **noShow** | No-show detection + marking logic. | crmManager |
| **conferencing** | Conferencing orchestration helper that picks adapters (seam to `integrations`). | (lib) |
| **calVideoSettings** | Per-event-type cal-video toggles. | (lib) |
| **video-call-guest** | Guest (no-account) video-call guest handling. | (lib) |
| **crmManager** | Booking → CRM sync orchestrator (seam to `integrations` CRM adapters). | tasker |
| **CalendarEventBuilder** | Builds the canonical calendar-event payload used to write to external calendars + for emails/SMS. | (lib; imported widely) |

→ `domain/bookings/AGENTS.md`. **`noShow`, `conferencing`, `calVideoSettings`, `crmManager` are seams, not engine**, and they live in booking-flavored wrappers; the actual external action is in `integrations/`. `CalendarEventBuilder` is the contract that connects bookings → external writes & notifications.

### `integrations/` — app store seam

The `features/` side of integrations is the *glue* layer that talks to `packages/app-store`:

| Module | Job | `features/*` deps |
|---|---|---|
| **apps** | App-store install/query/orchestrate in the features layer. | eventtypes |
| **credentials** | `Credential` vault: encryption, ref, never-expose-`key`. | apps, bookings, calendars, di, eventtypes, users, webhooks |
| **platform-oauth-client** | Platform OAuth client record helpers (the `PlatformOAuthClient` side that overlaps `identity`). | (lib) |
| **selectedCalendar** (again) | Read-side calendar selection — also `availability`. | flags |
| **calendars** (again) | Read-side cache plumbing — also `availability`. | availability, di, selectedCalendar |
| **calendar-subscription** (again) | Calendar feed-out per booking series (overlap with `bookings`). | bookings, flags, selectedCalendar |
| **conferencing** (again) | Adapter picker. | (lib) |
| **crmManager** (again) | CRM orchestration seam. | tasker |

→ `domain/integrations/AGENTS.md`. The actual adapters are in `packages/app-store`; these modules are the *conversation bridge* between bookings/events and the adapters. The 33 adapters that reach `prisma` directly (per `DEPENDENCY_MAP.md`) are the *instances*; these features are the *abstractions* they share.

### `workflows/` — trigger and durable logic

| Module | Job | `features/*` deps |
|---|---|---|
| **webhooks** | `Webhook` + `WebhookTriggerEvents` + scheduled triggers + dispatch. | CalendarEventBuilder, bookings, di, eventtypes, tasker, users |
| **tasker** | Background-task queue (`Task`): deferred + Scheduled-triggers + retry. The scheduler of `workflows`. | CalendarEventBuilder, booking-audit, bookings, credentials, di, eventTypeTranslation, webhooks |
| **form** / **form-builder** | Routing forms (definition + builder). `form` is the data; `form-builder` builds it; `form-builder` overlaps bookings because routing-form often produces a booking. See `events` note above for the split. | (`form-builder` → bookings) |

→ `domain/workflows/AGENTS.md`. Both `webhooks` and `tasker` are siblings feeding the workflows engine; `tasker` is the scheduler, `webhooks` is the subscription+dispatch. The agentic "agent step type" is added here in Python (per `domain/ai/AGENTS.md` + `domain/workflows/AGENTS.md`).

### `billing/` — credits + ledger

| Module | Job | `features/*` deps |
|---|---|---|
| **credits** | `CreditBalance` + `CreditPurchaseLog` + `CreditExpenseLog` + `CreditType` + `CreditUsageType`; the append-only ledger. | (lib) |

→ `domain/billing/AGENTS.md`. **Note:** the `billing` domain in Python also owns the `payments` *ledger*, but the `Payment` *charge* lives in `integrations` (Stripe/BTCPay/PayPal adapters). `features/credits` is the only direct feature module; the payment record itself is referenced from `bookings` and operated by `integrations`.

### `platform/` — observability + trust + public-API-shared

| Module | Job | `features/*` deps |
|---|---|---|
| **api-keys-legacy** | (also listed under identity — the *subject* of an API key is platform-account management). Decide: in Python, the **API key mint/revoke** is `platform`; the **auth decision** is `identity`. | redis |
| **data-table** | Segmentation/data-table view (Attributes & Segments UI). | auth |
| **deployment** | `Deployment` records. | (lib) |
| **filters** | `FilterSegment` expressions (segment evaluation). | (lib) |
| **feature-opt-in** | User-controllable flags layered over `Feature`/`UserFeatures`/`TeamFeatures`. | di, flags, membership |
| **flags** | Feature-flag evaluation. | cache, di, redis |
| **bot-detection** | Booking-flow bot/rate heuristic. | eventtypes, flags |
| **watchlist** | Trust/safety watch list + audit (`Watchlist`/`WatchlistAudit`/`WatchlistEventAudit`). | auth, bookingReport, di, users |
| **booking-audit** | **The audit producer** — `AuditActorRepository`, `BookingAuditRepository`, `BookingAuditProducerService`, `BookingAuditTaskConsumer`, `BookingAuditViewerService`, `BookingHistoryViewerService`. `lib/`-heavy with `di/`/`repository/`/`service/`. **This is the ancestor of the platform-wide audit sink.** | bookings, credentials, di, flags, membership, tasker, users |
| **bookingReport** | `BookingReport`/`WrongAssignmentReport` repositories + status. | (lib/repo) — actually `assignment-reason` is the sibling. |
| **assignment-reason** | `AssignmentReason` repository (RR allocation audit). | (lib/repo) |
| **troubleshooter** | Diagnostic surface. | (lib) |

→ `domain/platform/AGENTS.md`. **`booking-audit` is the audit sink's origin** — port its *interface*, generalize it across domains (in Python every domain emits to the platform audit sink), not just booking. `assignment-reason` + `bookingReport` + `watchlist` are the trust/reporting surface.

### `communication/` — carriers

| Module | Job | `features/*` deps |
|---|---|---|
| **notifications** | In-app notification generation/delivery + subscriptions. | (lib) |
| **translation** | The string/translation shim (mirror of `i18n` catalog consumers). | eventTypeTranslation |
| **eventTypeTranslation** | Per-event-type locale (also in `events`). | di, translation |

→ `domain/communication/AGENTS.md`. The actual *send* orchestration lives in `packages/emails`/`packages/sms`; these features are the *when/what-to-send* logic. `notifications` is independent of `bookings`/`workflows` at the features layer — those domains emit notification events; the carrier renders + sends.

### Cross-cutting / infra (no domain; dissolve into per-domain Python packages)

| Module | Job | Goes where |
|---|---|---|
| **di** | NestJS dependency-injection wiring (imports 26 siblings). | **No Python equivalent.** Each domain uses standard Python DI (FastAPI Depends / a small composition root). Nothing to port. |
| **cache** | Cache helpers. | Per-domain cache utility (mostly `integrations` for `CalendarCache`). |
| **redis** | Redis client wrapper. | Shared infra lib across domains. |
| **embed** | Embed-snippet helpers (frontend-side). | Frontend — not ported to backend. |
| **settings** | Per-user settings (ical subscriptions, etc.). | Splits across `identity`/`integrations`/`communication`. |
| **blocklist** | Email/domain blocklist. | `identity` (or a small platform-trust tool). |
| **url-shortener** | Short-link gen. | `platform` (utility) — but `events` `hashedLink` is the booking-flavored variant. |
| **components** | Render-helper components. | Frontend — not ported. |

## Dependency-driven build order (subdomain-first, not gravity-first)

From the graph, the leaves are the safe starting points. Order is roughly:

1. **Leaves w/ no `features` deps**: `holidays`, `ooo`, `travelSchedule`, `timezone`, `cityTimezones`, `filters`, `form`, `crmManager`/`noShow`(via crmManager→tasker), `assignment-reason`, `bookingReport`, `bookingReference`, `api-keys-legacy`, `blocklist`, `calendar-subscription`, `notifications`, `translation`, `url-shortener`, `eventTypeTranslation`, `selectedCalendar`, `embed/(unported)`.
2. **Single-level deps**: `membership`/`profile`/`users` (form a tight cluster with auth); `apps`; `host`; `calendars` (over availability); `data-table`; `platform-oauth-client`; `schedules` (depends on auth/availability/bookings — keep mid).
3. **The hub**: `availability` + `busyTimes` + `slots` (form the availability resolver cluster; depends on eventtypes/holidays/ooo).
4. **The gravity**: `bookings` (port last; needs most siblings); `eventtypes` (also depends on bookings; cycle — extract shared interfaces first).
5. **Audit/reporting tier**: `watchlist`, `booking-audit`, `tasker`, `webhooks` (workflows cluster).
6. **Glue**: `credentials`/`conferencing`/`calVideoSettings`/`video-call-guest` → into `integrations` after the app-store CLI is ported.

`eventtypes ↔ bookings` is a cycle in the import graph (each imports the other) — when porting to two separate Python services, **break the cycle by defining a shared read-model interface** (e.g. bookings reads *event-type snapshot* via events's published API; eventtypes reads *booking status* via bookings's published read model), never by either reaching into the other's models.

## Quick reference: each Python domain's porting source (features side only)

| Domain | Primary `packages/features` modules |
|---|---|
| `identity/` | auth, oauth, api-keys-legacy, platform-oauth-client (auth side) |
| `organizations/` | membership, onboarding, users(read), profile, watchlist (auth edge overlap) |
| `events/` | eventtypes, host, hashedLink, links, form, form-builder, eventTypeTranslation |
| `availability/` | availability, schedules, slots, busyTimes, holidays, ooo, travelSchedule, selectedSlots, timezone, cityTimezones, selectedCalendar, calendars |
| `bookings/` | bookings, bookingReference, calendar-subscription, noShow, conferencing, calVideoSettings, video-call-guest, crmManager, CalendarEventBuilder |
| `integrations/` | apps, credentials, selectedCalendar, calendars, calendar-subscription, conferencing, crmManager, platform-oauth-client (client side) |
| `workflows/` | webhooks, tasker, form (route resolution), form-builder (route resolution) |
| `billing/` | credits |
| `platform/` | api-keys-legacy (mint/revoke), data-table, deployment, filters, feature-opt-in, flags, bot-detection, watchlist, booking-audit, bookingReport, assignment-reason, troubleshooter, url-shortener |
| `communication/` | notifications, translation, eventTypeTranslation |
| `ai/` | (net-new; no `features` source) |

For full per-domain input (including routers, app-store adapters, prisma models), see `PLATFORM_MAP.md`'s "Domain → TS-source reference" and each `python/domain/*/AGENTS.md`.

## What this map does NOT capture

- **`lib/`-file granularity** — each module's `lib/` has many files; the *module* is the granularity here, not every `lib/*.ts`. Use the per-module `AGENTS.md` (in TS) or read `lib/` directly when porting a specific behavior.
- **`packages/lib`, `packages/trpc/server`, `packages/app-store`** — see `DEPENDENCY_MAP.md` and the other docs; not enumerated here.
- **Test-only files** — `*.test.ts`/`*.spec.ts` are tests, not ports. Port the behavior, write Python tests fresh.
- **`CalendarEventBuilder` is a special file-module** (it's `.ts` at `packages/features/`, not a folder) — it's the contract bookings↔calendar-write↔notifications all use. Port it as a *value object* / contract in the bookings domain.
