# Feature Inventory — Backend (dry list, grouped)

A flat, dry enumeration of every feature the backend server currently powers. Grouped by capability area. No analysis. Source-verified — each feature corresponds to a real tRPC procedure handler, a real `apps/api/v2` controller route, or a real feature module that the backend exposes. Existing version folders / the public API are treated as one (per the no-legacy rule).

Two backend surfaces contribute:
- **tRPC server** (`packages/trpc/server/routers/`) — the API the web app calls (viewer/admin/publicViewer/loggedInViewer). These are the `*.handler.ts` names under each router folder.
- **Public platform API** (`apps/api/v2/`) — the OAuth-scoped REST API external systems call. Controller-derived feature names.
- Plus cross-cutting backend packages: `packages/emails`, `packages/sms`, `packages/i18n`, `packages/features/*`, `packages/app-store/*` that provide behavior the routers expose.

> This doc is a *feature menu* — what the system does. For *where each feature's logic lives*, see `FUNCTIONALITY_INDEX.md` (planned). For *package boundaries* and *target Python domain*, see `DEPENDENCY_MAP.md` and `FEATURES_DOMAIN_MAP.md`.

---

## 1. Identity & access

### Authentication
- Local password login (`changePassword`, `verifyPassword`, `createAccountPassword`)
- Email verification (`sendVerifyEmailCode`, `resendVerifyEmail`, `verifyCodeUnAuthenticated`)
- Identity-provider login (Google, SAML, Office 365, Dub) — `packages/features/auth`
- **SAML SSO** — SAML identity-provider integration (`packages/features/auth/lib/identityProviders.ts`, `next-auth-options.ts`, `next-auth-custom-adapter.ts`)
- NextAuth session validation (web-app sessions)
- Two-factor removal (admin: `removeTwoFactor`)
- Account lock (admin: `lockUserAccount`)
- Password reset (admin-send: `sendPasswordReset`)
- Account self-delete (`me.deleteMe`, `me.deleteMeWithoutPassword`)
- Verified email/phone (platform API: `verify-email`, `verify-phone`, `request-email-verification`, `request-phone-verification`)
- **Impersonation** — admin acting as a user (audited; existing only as session-impersonation machinery in `packages/features/auth/lib/getServerSession.ts`, the impersonation bit on `next-auth-options.ts`, and the audit `AuditActor` DTO in `packages/features/booking-audit/lib/dto/types.ts`)

### Sessions / "me"
- Get current user (`me.get`)
- Update profile (`me.updateProfile`)
- Should-verify-email prompt (`me.shouldVerifyEmail`)
- Booking-unconfirmed count (`me.bookingUnconfirmedCount`)
- User top banners (`me.getUserTopBanners`)
- My stats (`me.myStats`)
- Platform "me" view (`me.platformMe`)

### Authorization & access control
- Role guard (USER_ROLE)
- Membership-role guard (per-team)
- Permission-flag guard
- PBAC guard (policy-based access control — ancestor of zero-trust policy)
- API-auth guard (`X-Cal-Client-Id` + `X-Cal-Secret-Key`)
- Optional API-auth guard
- OR-guard composition
- get-user / get-org / get-org-id / get-team / get-membership / get-optional-user decorators (authz data extraction)

### OAuth2 server (platform)
- Authorize endpoint (`oauth2.controller`)
- Token exchange / refresh (`exchange`, `refresh`, `token.input.pipe`)
- Atoms OAuth2 controller (embeddable variants)
- OAuth2 client registration & management (`oauth-clients.controller`)
  - List/get/create/update/delete OAuth clients
  - Managed users for OAuth clients (CRUD + outputs)
  - OAuth-flow (`/oauth-flow`)
  - Webhooks-by-OAuth-client (`oauth-client-webhooks.controller`)
  - OAuth client guard
- Token store & rotation (`tokens.module`, `tokens.service`, `tokens.repository`)
- Platform client keys (`KeysResponse.dto`)
- Verify-access-token & verify-client (provider introspection)

### OAuth2 (legacy) clients — *viewer*
- Create/update/delete OAuth client (`oAuth.createClient`, `updateClient`, `deleteClient`)
- Submit client for review (`submitClientForReview`)
- Generate auth code (`generateAuthCode`)
- List clients / user clients (`listClients`, `listUserClients`)
- Get client for authorization (`getClientForAuthorization`)

### API keys
- Create / edit / delete / list (`apiKeys.create/edit/delete/list/findKeyOfType`)
- Personal access tokens (legacy `api-keys-legacy`)
- `PlatformOAuthClient` (`platform-oauth-client` package) for personal-account OAuth

### SCIM / directory sync
- **SCIM Directory Sync** — `DSyncData` + `DSyncTeamGroupMapping` (Prisma models at `packages/prisma/schema.prisma:1785,1797`); external IdP group → team/membership mapping, replayable, idempotent
- Secondary email (verified-email confirmation traffic)
- **Delegation credentials** — `DelegationCredential` model; delegates per-account upstream-OAuth authority into the platform (used by calendar + integration adapters — referenced from `packages/platform/libraries/app-store.ts` and the atoms calendar hooks)

---

## 2. Organization & team management

- **Organizations** — `OrganizationSettings` (per-tenant config `schema.prisma:704`), self-hosted org creation, organization redirects, onboarding state machine (`OrganizationOnboarding`, `schema.prisma:2215`)
- **Teams** — team read/write — `packages/features/membership`; multi-team per user
- **Team Event Types (Round-Robin)** — scheduling type `ROUND_ROBIN`; rotation engine (`lucky-user.service`, `qualified-hosts.service`), `RRResetInterval`/`RRTimestampBasis` windows, audit via `AssignmentReason`; UI surface in `apps/api/v2/src/modules/teams/event-types/*`
- **Team Event Types (Collective)** — scheduling type `COLLECTIVE`; requires *all* hosts free across calendars; routed via the booking engine's collective branch
- **Managed Event Types** — scheduling-type `managed` (fixed host list, host-locked); managed-organization tier (`ManagedOrganization`, `schema.prisma:1859`)
- **Workspace Platform** — `WorkspacePlatform` model (`schema.prisma:2025`); reseller/managed-workspace tier managing sub-orgs; `PlatformBilling` + `OrganizationBilling` per-org plan config
- Managed organization tier — `ManagedOrganization` record + onboarding
- Memberships (user ↔ team, roles) — `Membership`, `MembershipRole`
- Per-team profile — `Profile`
- Second-email add + verify
- Team event types — `teams-event-types` controller/service/repository
- Team repository — `teams.repository`
- SSRF-safe URL config for team assets — `ssrfSafeUrlValidator`

### Admin / platform administration (Admin Panel)
Backend procedures + admin-panel routes under `apps/web/app/(use-page-wrapper)/settings/(admin-layout)/admin/**`.
- Admin Panel landing (`/admin`)
- User management — `/admin/users`, `/admin/users/[id]/edit`, `/admin/users/add`; backed by `admin.listPaginated`, `admin.lockUserAccount`, `admin.sendPasswordReset`, `admin.removeTwoFactor`
- Installable-apps management — `/admin/apps`, `/admin/apps/[category]`
- Feature flags — `/admin/flags`; backed by `admin.toggleFeatureFlag`, `admin.assignFeatureToTeam` / `unassignFeatureFromTeam`, `admin.getTeamsForFeature`
- SMS lock state — `/admin/lockedSMS`; `admin.getSMSLockStateTeamsUsers`, `admin.setSMSLockState`
- OAuth clients admin — `/admin/oauth`
- Self-hosted license key — `admin.createSelfHostedLicense`
- Coupon creation — `admin.createCoupon`
- Admin playground (incl. date-range filter preview) — `/admin/playground(/date-range-filter)`
- Watchlist admin view — `admin.watchlist` (with `WatchlistAudit`/`WatchlistEventAudit` audit feed)

### Delegation (cross-account authority)
- **Delegation** — `DelegationCredential` model; lets one account delegate upstream-OAuth authority (calendar/CRM/email) into the platform so the platform can act on the delegating user's behalf; consumed by `packages/platform/libraries/app-store.ts` and atoms calendar hooks (`useUpdateDestinationCalendars`, `useAddSelectedCalendar`, `useRemoveSelectedCalendar`)
- Per-delegation scope + revocation surface
- Pairs with SCIM/Directory Sync for delegated org-wide flows

### Analytics & insights dashboard
- **Insights Dashboard** — the enterprise reporting/analytics surface; reads from the booking audit + denormalized views (`BookingDenormalized`), credits ledger (`CreditExpenseLog`), watchlist, attribute/segment data-table
- Aggregation/statistics — `me.myStats` (per-user), `admin` list-page stats (per-team, per-org over `BookingReport`/`AssignmentReason`)
- Saved segments / saved-filter-segment view — `apps/web/modules/data-table/components/segment/SaveFilterSegmentButton.tsx`, backed by the `FilterSegment` API (section 17)
- Booking-history viewer (audit-backed) — `getBookingHistory` procedure
- Watchlist feed (audit-backed)
- *Foundational data exists today as audit + denormalized views; the cohesive product "dashboard" is net-new and built on top.*

---

## 3. Event types — the catalog

### CRUD & management
- List/get/delete event types (`eventTypes.list`, `get`, `delete`)
- List with team (`listWithTeam`)
- Bulk fetch (`bulkEventFetch`)
- Get by viewer (`getByViewer`)
- Get public (booking-page-side, hashed/private) (`get` in `eventTypes/procedures`)
- Search team members for assignment (`searchTeamMembers`)
- Bulk-update default location (`bulkUpdateToDefaultLocation`)
- Mass-apply host location (`massApplyHostLocation`)
- Get active-on options (`getActiveOnOptions`)

### Hosts & host groups / round-robin configuration
- Get hosts for assignment (`getHostsForAssignment`)
- Get children for assignment (`getChildrenForAssignment`)
- Get hosts with location options (`getHostsWithLocationOptions`)
- Get hosts for availability (`getHostsForAvailability`)
- Get user event groups (`getUserEventGroups`)
- Get event types from group (`getEventTypesFromGroup`)
- Export hosts for weights (`exportHostsForWeights`)

### Hashed / private links
- Get hashed link(s) (`getHashedLink`, `getHashedLinks`)

### Event-type webhook subscription
- Event-types-webhook subscription controller (`event-types-webhooks.controller`)

### Public booking-page access (Atom / embeddable)
- Atom event-types read (`atoms.event-types.controller`) — embeddable widget-side
- Get atom public event type query params

### Phone call event types
- Create phone-call event type (`create-phone-call`)

### Instant meeting
- **Instant Meeting** — "book right now" event type; `EventType.instantMeetingParameters`, `instantMeetingExpiryTimeOffsetInSeconds`, `instantMeetingSchedule` (defined in `packages/features/eventtypes/repositories/eventTypeRepository.ts`); runtime token via `InstantMeetingToken` Prisma model; encapsulates the "skip slot selection, book immediately" flow

### Event-type private links (Booker gated)
- Private-links CRUD (`event-types-private-links.controller`)

---

## 4. Schedules & availability

### Schedule management
- Available-slots via platform (`available-slots` controller/service)
- Create / get / update / delete / list schedules (`schedules.controller`, `schedules.service`)
- Get default schedule
- Schedule-updated view
- Per-user schedules via internal API (`scheduleRouter` under `availability`)

### Availability internal API
- List user availability (`availability.list`)
- User availability (`availability.user`)
- Calendar overlay slots (`availability.calendarOverlay`)
- List team availability (`availability.listTeam`)
- User-availability service (platform-side)

### TZ & timezones
- Timezones listing (`timezones.controller`, `timezones.service`)

### Travel schedules
- Get travel schedules (`travelSchedules.getTravelSchedules`)

---

## 5. Slot generation (the resolver)

- Get schedule slots (`slots.getSchedule`)
- Is slot available (`slots.isAvailable`)
- Reserve slot (`slots.reserveSlot`)
- Remove selected slot (`slots.removeSelectedSlot`)
- Slot-generation services (`slots-input`, `slots-output`, `slots-worker`) incl. Buck worker
- **Slot reservation** (platform 2024-09-04) — `reserve-slot` + `get-reserved-slot`
- Dynamic event-type slots & reschedule-uid slots (`slots/e2e`)

---

## 6. Calendar reads / busy times

- Connected calendars (`calendars.connectedCalendars`)
- Set destination calendar (`calendars.setDestinationCalendar`)
- Set destination reminder (`calendars.setDestinationReminder`)
- Cal-unified-calendars (Google unified) — create/list/update/freebusy/list-connections
- Platform calendars — connected list, busy times, ICS, delete-credentials
- Calendars cache service + processor
- Calendars-of-event-type (busy overlay)
- Holiday conflicts (`holidays.checkConflicts`)
- Supported-countries holiday listing (`getSupportedCountries`)
- User holiday settings (`getUserSettings`, `updateSettings`, `toggleHoliday`)

### Out-of-office
- Create/update OOO entry (`outOfOfficeCreateOrUpdate`)
- List OOO entries (`outOfOfficeEntriesList`)
- Delete OOO entry (`outOfOfficeEntryDelete`)
- OOO reasons (`outOfOfficeReasons`)
- Platform OOO controller + `is-user-ooo` guard

---

## 7. Bookings — lifecycle

### Internal API (web app)
- Find / get booking (`bookings.find`, `bookings.get`)
- Confirm booking (`bookings.confirm`)
- Add guests (`bookings.addGuests`)
- Edit location (`bookings.editLocation`)
- Request reschedule (`bookings.requestReschedule`)
- Get booking attendees (`bookings.getBookingAttendees`)
- Get booking details / history (`bookings.getBookingDetails`, `getBookingHistory`)
- Report a booking (`bookings.reportBooking`)
- Wrong-assignment report (`bookings.reportWrongAssignment`, `updateWrongAssignmentReportStatus`, `getWrongAssignmentReports`, `hasWrongAssignmentReport`)

### Public platform API
- Create booking (`bookings.controller`) incl. recurring + variable-length + seated
- Cancel booking (`cancel-booking`)
- Reschedule booking (`reschedule-booking`)
- Reassign booking (`reassign-booking`)
- Add attendee / remove attendee / add guests
- Update location (`update-location`)
- Mark absent / mark-no-show (`mark-absent`, `mark-no-show`)
- Booking access auth (booking-uid guard)
- Calendar links (`calendar-links.output`)
- Booking references (`booking-references`)
- Booking PBAC guard

### Booking services
- Regular booking, recurring booking, booking-cancel
- Booking attendees / attendees-remove
- Booking event-handler service
- Emails+SMS booking service + no-slots-notification service
- Booking-limits / booking-and-duration-limits check services
- Booking-location / location-credential / location-calendar-sync / location-integration services
- Booking-video service
- Booking-references service (writes external-calendar & video links)
- Cal-video service + cal-video output service
- Booking-slot selection / round-robin (`lucky-user.service`, `qualified-hosts.service`)
- Booking-history viewer (audit)

### Booking seats
- Booking-seats module (`booking-seat` controller/repository)
- Seated-bookings e2e (capacity-managed event types)

### Cal-Video recordings
- Get cal-video recordings (`calVideo.getCalVideoRecordings`)
- Get download link of recordings (`calVideo.getDownloadLinkOfCalVideoRecordings`)
- Get meeting information (`calVideo.getMeetingInformation`)

### Calendar-subscription (per booking series)
- Calendar subscription (ICS feed per booking — `calendar-subscription.feature`)

### Guests
- Video-call-guest (no-account video guests)

---

## 8. Round-robin allocation

- Lucky-user rotation service (`lucky-user.service`)
- Qualified-hosts service (`qualified-hosts.service`)
- Assignment reason (`assignment-reason` package, `AssignmentReason` model) — audit per allocation
- RR reset interval / timestamp basis (event-type config → allocation fair-window)
- Manage-event-types (managed assignment)

---

## 9. Video & conferencing

### Conferencing
- Get conferencing apps (`conferencing.get-conferencing-apps`)
- Default conferencing app (`get-default-conferencing-app`, `set-default-conferencing-app`)
- Get conferencing apps OAuth URL
- Per-user default conferencing (`updateUserDefaultConferencingApp`)
- Google Meet, Office365 video, Zoom video — platform services
- Conferencing-apps atom controller
- Cal-Video (in-house) — incl. settings
- Booking-side conferencing chooser (`conferencing` package)

### Video recordings
- **Video Recordings** — get cal-video recordings (`calVideo.getCalVideoRecordings`), get-download-link (`calVideo.getDownloadLinkOfCalVideoRecordings`), get-meeting-information (`calVideo.getMeetingInformation`); recording-email-service (`packages/emails/recording-email-service.ts`), daily-video email presentation (`packages/emails/daily-video-emails.ts`)
- `CalVideoSettings` + `VideoCallGuest` per-event-type toggles (`packages/features/calVideoSettings`, `packages/features/video-call-guest`)
- Recording download-link issuance (signed) per recording

---

## 10. Credentials & app-store

### App store management
- List apps (`apps.listLocal`)
- App metadata (user-installed apps, by name)
- Add app, app by ID (`apps.appById`)
- Save app keys / check global keys (`apps.saveKeys`, `apps.checkGlobalKeys`)
- App credentials by type (`apps.appCredentialsByType`)
- Update app credentials (`apps.updateAppCredentials`)
- Toggle app (`apps.toggle`)
- Location options (`apps.locationOptions`)
- Default conferencing app toggle / set / get
- Query for dependencies (`apps.queryForDependencies`)
- Integrations list (`apps.integrations`)
- GCal check (`apps.checkForGCal`)
- `apps.module` + repository

### Credential vault
- Delete credential (`credentials.deleteCredential`)
- Credential read/write (vault) — `credential.module`, `credentials.repository` (platform)
- **Never expose `credential.key`** (platform rule)
- Destination calendars CRUD (`destination-calendars.controller`)
- Selected calendars CRUD (`selected-calendars.controller`/`repository`)

### App-store adapters (152)
- Calendar adapters — Google, Office365, Exchange 2013/2016, CalDAV, Apple, ICS-feed, Feishu, Lark, Nextcloud
- Video adapters — Zoom, Google Meet, Daily, Jitsi, Webex, Whereby, Huddle01, Mirotalk, Eightxeight, Office365 video, Sirius/Shimmer/Sylaps, Tandem, Granola, Jelly, Demodesk, Lyra, Riverside, Signal, SYNC.Video, etc.
- CRM adapters — Hubspot, Salesforce, Pipedrive, Zoho CRM, Zoho Bigin, Zoho Calendar, Closecom, Attio, HubSpot.
- Payment adapters — Stripe, PayPal, BTCPay, mock-payment, hitpay, alby
- Communication adapters (in platform_features/apps/notifications) — Slack, Discord, MS Teams (where present)
- Misc — weather-in-calendar, ICS, giphy, etc.

---

## 11. Workflows & webhooks

> Includes **Workflows (Automations)** as the user-facing product name: triggered, durable logic — the ancestor of the agentic Workflows feature.

### Workflows (Automations)
- Trigger catalog — `WebhookTriggerEvents` (`BOOKING_CREATED`, `BOOKING_RESCHEDULED`, `BOOKING_CANCELLED`, `NO_SHOW`, form-submitted, …) — defined in `packages/features/ee/workflows/lib/constants.ts`
- Per-event-type / team / org workflow binding
- Action steps — send email, send SMS (via `packages/sms`), external webhook, sleep/wait, branch on attribute/segment membership, calendar-write
- Workflow viewer: list/get/test-trigger (`webhook.*` procedures)
- Workflow constants & step-type system (`packages/features/ee/workflows/lib/constants.ts`)
- Routing-form-driven entry (see **Routing Forms** below)

### Webhook subscriptions (internal API)
- Create / get / edit / delete / list (`webhook.create`, `get`, `edit`, `delete`, `list`)
- Get by viewer (`webhook.getByViewer`)
- Test trigger (`webhook.testTrigger`)
- 5 subscription scopes (user / team / event-type / oauth-client / generic) — distinct services + outputs + guards per scope
- Webhook URL validation (`validate-webhook-url`, SSRF-safe)

### Webhooks (platform API)
- Webhook CRUD (`webhooks.controller`)
- Event-type / team / oauth-client webhook services
- Webhook input/output pipes (shape transforms)
- `get-webhook-decorator`
- 3 webhook guards (is-user-webhook, is-user-event-type-webhook, is-oauth-client-webhook)

### Routing forms
- **Routing Forms** — routing-form definition (`form-builder` event-type routing UI) and definitions (`form` package)
- Routing-form submission schema (`ZSubmitClientInputSchema`, `ZSubmitClientOutputSchema`)
- Routing-form answer → route resolution to event types / external URL (`form` package); the routing decision is deterministic + auditable (a mis-route is customer-trust issue)
- Routing-form answer → workflow step (cross-cuts with Workflows Automations)

### Workflow triggers & scheduled triggers (`WebhookScheduledTriggers`, `ReminderType`)
- Booking-event-handler service (`booking-event-handler.service`)
- Tasker queue / scheduled trigger dispatch (`tasker.service` and children)
- Calendars tasker (sync + trigger tasker, calendar sync in background) — `calendars-sync-tasker`, `calendars-trigger-tasker`, `calendars-tasker`, `calendars-task`, plus booking-emails-sms sync/task/trigger-tasker
- Webhook trigger events enum (`WebhookTriggerEvents`) — booking created/rescheduled/cancelled, no-show, form submitted, etc.

### Deployments
- Deployment setup (`deploymentSetup.update`, `deploymentSetup.validateLicense`)
- Platform deployments module (records + service)

---

## 12. Billing & payments

### Credits (the ledger)
- CreditBalance viewer (per-user, per-org)
- CreditPurchaseLog, CreditExpenseLog, CreditUsageType, CreditType
- Top-up purchase flow
- Self-hosted license key (`admin.createSelfHostedLicense`)
- Coupon creation (`admin.createCoupon`)
- PlatformBilling / BillingMode / BillingPeriod (per-org plan config)

### Payments (operations)
- Charge card (`payments.chargeCard`) — viewer-side payment
- Stripe webhook handling (Stipe inbound)
- Stripe controller + service + utils (state, return-to, per-tenant SDK)
- Payment lifecycle on booking (platform)
- PaymentOption (paid on booking/after)

---

## 13. Notifications & messaging

### Email
- Email manager (`packages/emails`)
- Auth email service, billing email service, daily-video-emails
- Booking-emails+SMS sync/task/trigger-taskers (post-booking dispatch)
- Platform email module (email controller + service)

### SMS
- SMS manager (`packages/sms`), attendee SMS
- SMS lock-state per team (admin)

### In-app notifications
- Notification generation + delivery
- NotificationsSubscriptions (per-user/unsubscribe per channel)

### i18n
- Locale negotiation
- i18n server (`packages/i18n`, including `locales/en/common.json`)
- i18n router procedure (`i18n.handler`)
- Event-type translation (per-locale name/description + auto-translate) — `eventTypeTranslation`
- Translation package + per-locale fallback rules

### Bookings emails/e2e
- Emails confirm-emails / user-emails (booking confirmation email spec)

---

## 14. Reminders & no-show handling

- ReminderMail (scheduled reminder on booking)
- Set destination reminder (`calendars.setDestinationReminder`)
- ReminderType enum
- WebhookScheduledTriggers run reminder dispatch
- No-show detection (`noShow` package, `handleMarkNoShow`)
- No-show triggered actions (booking-emails-sms + webhook-trigger)

---

## 15. Audit & reporting

### Booking audit
- Booking audit actor repository + audit repository (`packages/features/booking-audit`)
- Booking audit producer service
- Booking audit task consumer
- Booking audit viewer service (Booking history viewer)
- Audit task (tasker)

### Reporting
- Booking report (`BookingReport` + reason + status)
- Wrong-assignment report (`WrongAssignmentReport` + status)
- Booking-history viewer (`getBookingHistory`)
- User booking report (`reportBooking`)

### Watchlist (trust/safety)
- Watchlist (`Watchlist` + type + action + source)
- Watchlist audit (`WatchlistAudit`, `WatchlistEventAudit`)
- Watchlist access via admin router (`admin.watchlist`)

### Assignment reason
- `AssignmentReason` repository (round-robin per-allocation audit)
- `assignment-reason` package

---

## 16. Feature flags & opt-ins

- `Feature` model, UserFeatures, TeamFeatures, FeatureType
- Feature-flag toggle (`admin.toggleFeatureFlag`)
- Get teams for feature / assign / unassign (`admin.assignFeatureToTeam` etc.)
- Per-team/user `feature-opt-in`
- Flags package + cache + redis-backed evaluation
- Bot-detection (`bot-detection` feature; flags-coupled)

---

## 17. Attributes & segments

> **Attributes & Segments** is the enterprise feature. Attributes are typed properties on users/teams; Segments are saved filter expressions over those attributes; both feed Workflows filters, the data-table view, and (eventually) agent policy decisions.

- **Attribute definition** — `Attribute`, `AttributeType` (string/number/enum), `AttributeOption` (enum options)
- **Attribute assigned to user** — `AttributeToUser` (the membership-edge payload)
- **Filter segments** — `FilterSegment` + `FilterSegmentScope` (user / team / org / global); router procs `filterSegments.create / delete / list / update / preference`
- **Data-table views** — `data-table` package (`packages/features/data-table`); admin/member segmentation UI
- **Profile-permission processor** — `ProfilePermissionProcessor` usecase (segment-based access)
- Segment evaluation consumed by Workflows (workflow-step branching) and Reporting

---

## 18. Platform mechanics (cross-cutting)

- CORS allow-list (`lib/is-origin-allowed`) — security-critical
- Request id middleware + interceptor
- Endpoint throttler decorator (`lib/endpoint-throttler-decorator`)
- Pagination contract (cursor/shape) — external SDKs depend on this
- Response envelope DTO
- Swagger / OpenAPI generation + copy swagger module
- Exception filters: HTTP, Prisma, Zod, Calendar service exception, TRPC exception (these define error-body shape)
- OAuth2 filters (oauth2-http exception, oauth2-redirect exception) + oauth2-error service — these are OAuth2-spec-conformance error shapes
- Raw body (for HMAC webhook sign verification)
- Throttler guard (custom, Redis-backed)
- Sentry instrument + logger + logger-bridge

---

## 19. Agentic AI (net-new — no TS source to port)

> The agentic layer is the reason for Python. It is entirely greenfield: no existing implementation in the TS backend. The closest ancestors are the PBAC guard (`apps/api/v2/src/modules/auth/guards/pbac/pbac.guard.ts`) — the policy engine the agent layer strict-supersets — and the booking-audit producer (`packages/features/booking-audit`) — the audit pattern the agent layer generalizes across all domains.

### MCP gateway (the agent → service seam)
- **MCP (Model Context Protocol) gateway** — the single entrypoint agents use to call platform services; sits in `domain/ai/`
- One MCP tool per capability (e.g. `availability.check_availability`, `bookings.get_booking`, `bookings.create_booking`, `events.list_event_types`)
- Tool registry — provider-agnostic; tools are functions with typed schemas (Pydantic in, Pydantic out), not LLM-specific
- Composite skills — multi-step tool chains the agent can invoke as a unit (e.g. "find a slot and book it" = `check_availability` → `create_booking`)
- Streaming responses — agent receives tool results incrementally; long-running tools (slot generation, calendar fetch) stream partial results

### Scoped tokens (per-session authority)
- **Per-session scoped tokens** — every agent session mints a scoped token via `domain/identity`; agents never hold user credentials
- Token carries: actor (agent + owning user), scopes (which tools/capabilities), expiry, rate limits
- Token is short-lived (session-scoped), revocable, auditable
- Token is the **only** credential an agent presents to any service — services never see the user's session

### Zero-trust policy (per-call authorization)
- **Policy engine** — strict superset of the existing PBAC guard; lives in `domain/identity` (or a dedicated `domain/platform/security`); gates every agent action
- **Every** MCP tool call runs `authorize(token, action, resource)` **before** the tool executes — no exception, no bypass
- Policy decisions consider: actor identity, scopes, resource ownership, organization/tenant boundary, segment/attribute membership, time-of-day, rate limits
- **Read vs. write distinction** — read tools (slot queries, booking reads) are auto-authorized for in-scope resources; write tools (create/cancel booking, calendar writes, CRM sync) require explicit policy grant
- **Confirmation gates** — destructive or external-side-effect writes (cancel booking, send email, calendar write) require human confirmation before the agent may execute; the gate is a policy decision, not a tool implementation detail
- Deny by default; allow-listed actions only; every deny is audited with the policy reason

### Instructions (the agent's operating contract)
- **System instructions / agent prompt** — the contract the agent operates under; defines: available tools, allowed actions, required confirmations, audit obligations, refusal behaviors
- Instructions are **per-session** and **per-role** — a "scheduling assistant" agent has different instructions than a "data analyst" agent even if both run under the same user
- Instructions enforce: never exfiltrate credentials, never call tools outside the scoped token, always surface confirmation gates to the user, always cite the resource acted upon
- Instructions are **versioned and audited** — every agent session records which instruction version it ran under, so post-hoc review can reconstruct what the agent was told to do

### Audit (every agent action is recorded)
- **Per-call audit** — every MCP tool invocation emits an audit record: actor (agent + user), action, resource, decision (allow/deny), policy reason, timestamp, request id
- Audit sink — `domain/platform/` audit (generalized from `booking-audit`); every domain emits to it, the agent layer is the heaviest emitter
- Audit is **non-bypassable** — the policy engine emits the audit record as part of the authorize call, before the tool runs; a denied call is audited identically to an allowed call
- Retention + replay — audit records support after-the-fact reconstruction of any agent session for security review and incident response

### Access (what the agent can reach)
- **Read access** — agent can read: availability, event types (in-scope), bookings (in-scope, non-private), schedules, calendars (busy-only), attributes/segments (metadata)
- **Write access (gated)** — agent can write (with confirmation gates): create booking, reschedule booking, cancel booking, send notification, calendar write, CRM sync
- **No access** — agent never sees: credentials (`credential.key`), other users' private bookings, raw OAuth tokens, payment instruments, secrets of any kind
- **Tenant boundary** — agent is scoped to the owning user's organization; cross-tenant access is denied at the policy layer, not the tool layer

---

## Feature-area count (rough sanity)

| # | Area | Approx feature count |
|---|---|---|
| 1 | Identity & access | ~50 |
| 2 | Organization & teams (incl. Delegation, Workspace Platform, Admin Panel, Analytics) | ~35 |
| 3 | Event types (incl. Instant Meeting) | ~32 |
| 4 | Schedules & availability | ~12 |
| 5 | Slot generation | ~5 |
| 6 | Calendar reads & busy | ~14 |
| 7 | Booking lifecycle | ~30 |
| 8 | Round-robin allocation | ~5 |
| 9 | Video & conferencing (incl. Video Recordings) | ~12 |
| 10 | Credentials & app-store | ~30 + 152 adapters |
| 11 | Workflows & webhooks (incl. Automations, Routing Forms) | ~28 |
| 12 | Billing & payments | ~14 |
| 13 | Notifications & messaging | ~15 |
| 14 | Reminders & no-show | ~7 |
| 15 | Audit & reporting | ~14 |
| 16 | Feature flags & opt-ins | ~7 |
| 17 | Attributes & segments | ~6 |
| 18 | Platform API mechanics | ~10 |
| 19 | Agentic AI (net-new — MCP, scoped tokens, zero-trust policy, audit) | ~20 |
| **Total** | | **~346 backend features (~300 existing + ~46 net-new agentic/enterprise)** |

## Reading the list

For each entry above, the **logic** lives in `packages/features/<module>` or `packages/lib/<file>`; the **API contract** is either a tRPC router procedure (`packages/trpc/server/routers/viewer/<router>/<name>.handler.ts`) or a platform REST controller (`apps/api/v2/src/.../<name>.controller.ts`). When implementing in Python, cross-reference this list with `FEATURES_DOMAIN_MAP.md` (which module → which target domain) to lift entries into `python/domain/<domain>/`.

---

## Known gaps in this list (adds honesty, not versioning)

The list was built from grep'd handler files + controllers + feature-module names. Three categories I scanned but did not fully enumerate by name:

1. **152 app-store adapters** — listed by category, not name. Documentation of each lives in `packages/app-store/<adapter>/`.
2. **Email/SMS templates** — features are listed; each named template lives in `packages/emails/` (template library).
3. **Booking-page public flow** — the `publicViewer/event.ts` procedure exposes booking-page-side operations (slots query, public event type, public booking submission); it's a thin entry and the actual flows live in `packages/features/bookings/Booker/`.
4. **Embedded apps integrations** (e.g. `formbricks`, `data-table`, `embed`) appear as `apps/web/modules` — frontend-driven but backend-supported features; covered here only where backend routers/controllers expose them.

This list is **characterized as dry + grouped**; it is intentionally **not** exhaustively exhaustive by name in those four areas, where enumeration-by-grep shines best done when you're about to port that specific category (start with `app-store-cli` — port the generator, not the 152 adapters by hand).
