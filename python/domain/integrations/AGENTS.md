# Domain: Integrations & App Store

> 150+ external adapters (calendars, video, CRM, payments) behind one seam.

## Overview

This is the app-store — every external system the platform talks to. Each adapter is a self-contained module that knows how to OAuth in, store credentials, sync calendar/events, create video rooms, push to CRM, or take a payment. The domain's job is to expose a **uniform, vendor-agnostic seam** above all of them: the booking engine doesn't know whether the calendar is Google or Exchange; it asks `integrations.create_calendar_event` and stores the reference. This is also where the **zero-trust integration app** story lives.

## Originating TypeScript surfaces

- `packages/app-store/*` (152 adapters), `packages/app-store-cli/`, `packages/features/apps/`, `packages/features/credentials/`, `packages/features/selectedCalendar/`, `packages/features/calendars/`, `packages/features/conferencing/`, `packages/features/crmManager/`, `packages/features/calVideoSettings/`, `packages/features/calendar-subscription/`, `packages/features/oauth/`
- `packages/trpc/server/routers/viewer/{apps, calendars, calVideo, credentials, oAuth, googleWorkspace}`
- Prisma: `App`, `AppCategories`, `Credential`, `SelectedCalendar`, `DestinationCalendar`, `Account`, `CalendarCache`, `DelegationCredential`

## Scope

### What lives here

- **App store catalog** — `App` list + metadata, install/uninstall flow, per-app configuration schemas (`apps.schemas.generated.ts`, `apps.keys-schemas.generated.ts`, `apps.server.generated.ts` — generation from app-store-cli, **not modified by hand**).
- **Adapters** — grouped:
  - **Calendars** — `googlecalendar`, `office365calendar`, `exchangecalendar`, `exchange2013/2016calendar`, `caldavcalendar`, `applecalendar`, `ics-feedcalendar`, `feishucalendar`, `larkcalendar`, `nextcloudtalk`, etc.
  - **Video/conferencing** — `dailyvideo`, `googlevideo`, `office365video`, `zoomvideo`, `jitsivideo`, `webex`, `whereby`, `huddle01video`, `element-call`, `eightxeight`, etc.
  - **CRM** — `hubspot`, `salesforce`, `pipedrive-crm`, `closecom`, `zohocrm`, `zoho-bigin`, `attio`, `pipedrive`, ...
  - **Payments** — `stripepayment`, `paypal`, `btcpayserver`, `hitpay`, `mock-payment-app`.
  - **Other** — analytics, chat/AI assistants, automation bridges, weather-in-your-calendar, giphy.
- **Credential vault** — `Credential` storage (encrypted; `credential.key` never exposed), `DelegationCredential` for delegated access, per-app `Account` records for upstream OAuth accounts.
- **Calendar sync & cache** — `SelectedCalendar` (which calendars a user opts in to read), `DestinationCalendar` (write target), `CalendarCache` (busy-time cache), token refresh, stale-cache handling, incremental sync.
- **Conferencing orchestration** — `conferencing`/`getVideoAdapters`: pick the right video adapter from the event type location pref, create the room, resolve the join URL.
- **CRM sync** — `crmManager`: push bookings/attendees to the configured CRM, keep the link in `BookingReference` (read side owned by `bookings`).

### What does NOT live here

- Tokens are minted/validated by `identity/` — this domain consumes scoped tokens for its own service-to-service work.
- The booking itself → `bookings/` (this domain does what `bookings` tells it and returns references).
- Billing/payment *state* → `billing` (this domain performs the charge via the adapter; `billing` owns the `Payment` record and ledger).

## Key models & invariants

- An **install** is `(App, owner, configuration)`. Per-install credentials are scoped to that install — never shared across installs/users.
- `Credential` records hold encrypted tokens; the `key` field is **never** selectable/exposed by any query (platform-wide rule).
- `SelectedCalendar` directions: read vs destination. Writes flow to `DestinationCalendar`; reads come from `SelectedCalendar` → busy-time cache.
- Video selection is policy, not type-check: event type location pref → adapter resolver → adapter `createMeeting` → URL stored on the `BookingReference`.
- Token refresh is a hidden state machine: stale-token handlers must be idempotent and never recurse.

## API surface (the uniform seam)

- `integrations.list_apps`, `install_app`, `uninstall_app`
- `integrations.create_calendar_event`, `update_calendar_event`, `delete_calendar_event`, `list_calendars`, `sync_calendar`
- `integrations.create_meeting`, `get_meeting`
- `integrations.push_to_crm`, `sync_crm`
- `integrations.create_payment`, `refund_payment`
- Agent/MCP tools mirror the read side: `list_connected_apps`, `get_calendar_events`, `list_calendars`. Write tools (create meeting, write CRM) exist but are *heavily* gated — these touch external systems under the user's consent.

## Zero-trust integration story

- Every adapter is an **unprivileged client of the platform**, even though it holds upstream OAuth tokens. It can't assume trust from the booking or org domain.
- Per-install scoped credentials: never reuse a user's token across installs.
- Sandbox where possible: destructive adapters (CRM writes, payments, calendar deletes) require explicit consent scopes and audit.
- Adapter execution timeouts and quarantines — a misbehaving adapter cannot hold the platform up or read outside its scope.

## Migration notes

- The generated `*.generated.ts` files are produced by `app-store-cli`. **Do not port them by hand** — port the CLI and the source app definitions, and regenerate.
- ~80% of the 152 adapters share a common template (visible in `_generated.ts` files) — identify and port the template first, then each adapter becomes a metadata file, not a code file.
- The credential vault is a security boundary: its encryption scheme and key rotation must be in place before any adapter ships.
- Calendar-cache invariants (idempotent sync, incremental cursor, stale-token handling) are a real bug class — reproduce the TS handler behavior.

## Adapter scoping

The TypeScript origin ships ~150 adapters; most are long-tail. The tiered keep/reduce/cut decision lives in [`docs/ADAPTER_TIERS.md`](docs/ADAPTER_TIERS.md) — the Python port implements only the adapters that survive that tiering (product-core at minimum, segment-dependent only if the target market requires it). Apply the tiering before porting; do not port the full 152 by default.

## Don't

- Don't expose `credential.key` in queries or logs (platform rule).
- Don't talk to external systems from outside this domain — go through the seam, save references in the owning domain.
- Don't modify `*.generated.ts` directly.
- Don't let adapters assume trust from other domains — adapters are least-privilege clients.
