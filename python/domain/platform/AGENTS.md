# Domain: Platform, Observability & Trust

> Ops, rate limits, audits, reports, deployments, the public platform API.

## Overview

The cross-cutting ops and trust surface, plus the **public platform API** (the NestJS `apps/api/v2`). It is the home of attributes & segments (entered via `filterSegments`) — a feature you explicitly want for enterprise — plus rate limiting, audit, feedback, deployments, reporting, and the API keys surface. This is the "platform" in "platform as a managed workspace."

## Originating TypeScript surfaces

- `apps/api/v2/` (the NestJS platform API), `packages/platform/`, `packages/features/deployment/`, `packages/features/feedback/`, `packages/features/filters/` segments + `filterSegments`, `packages/features/data-table/` (segmentation UI), `packages/features/troubleshooter/`, `packages/features/api-keys-legacy/`, `packages/features/flags/`, `packages/features/feature-opt-in/`, `packages/features/bot-detection/`, `packages/features/watchlist/`, `packages/features/bookingReport/` overlap, `packages/features/assignment-reason/` overlap
- `packages/trpc/server/routers/viewer/{apiKeys, feedback, filterSegments, deploymentSetup, admin}`
- Prisma: `ApiKey`, `RateLimit`, `Feedback`, `Deployment`, `Feature`, `UserFeatures`, `TeamFeatures`, `FeatureType`, `Watchlist`, `WatchlistAudit`, `WatchlistEventAudit`, `WatchlistType`, `WatchlistAction`, `WatchlistSource`, `Attribute`, `AttributeType`, `AttributeOption`, `AttributeToUser`, `FilterSegmentScope`, `FilterSegment`, `InternalNotePreset`, `BookingReport`, `BookingReportReason`, `BookingReportStatus`, `SystemReportStatus`, `WrongAssignmentReport`, `WrongAssignmentReportStatus`, `AssignmentReason`, `AssignmentReasonEnum`, `VerifiedNumber`, `VerifiedEmail`

## Scope

### What lives here

- **Public platform API** — the typed,-auth-scoped REST surface (`apps/api/v2`) that lets external systems (and external agents) operate on the platform with `PlatformOAuthClient` tokens; `AccessToken`/`RefreshToken`, `AccessScope`.
- **API keys** — `ApiKey` legacy (`api-keys-legacy`) + scoped API keys for programmatic access.
- **Rate limiting** — `RateLimit`: per-key/per-user/per-IP throttles, burst policy.
- **Attributes & Segments** — `Attribute`/`AttributeType`/`AttributeOption`/`AttributeToUser`: the **Attributes & Segments** enterprise feature. A user/team has attributes; `FilterSegment` (with `FilterSegmentScope`) is a saved segment expression over those attributes. Used by `workflows` filters and the data-table.
- **Feature flags & opt-in** — `Feature`/`UserFeatures`/`TeamFeatures`/`FeatureType`, feature-opt-in: which capabilities are enabled per user/team/org.
- **Audit & watchlist** — `Watchlist`/`WatchlistAudit`/`WatchlistEventAudit` for trust/safety monitoring; also the canonical audit sink (every domain emits audit here).
- **Reports** — `BookingReport`, `WrongAssignmentReport`: user- or system-raised reports of issues, with status workflows.
- **Feedback & deployment** — `Feedback`, `Deployment` records; troubleshooter.
- **Verified identity assets** — `VerifiedNumber`, `VerifiedEmail`: phone/email provenance for notifications.
- **Bot detection** — rate-limit/Input sanity checks for booking flows.

### What does NOT live here

- Identity/auth decisions → `identity/` (this domain mints API keys and platform tokens but defers authz to `identity`).
- How workflows *use* segments → `workflows/` (this domain owns the segment data and expression evaluator).
- Booking reports *on bookings* → the `BookingReport` row lives here, the booking facts come from `bookings/`.

## Key models & invariants

- `ApiKey` tokens are hashed at rest, scoped, revocable, rate-limited, and audited.
- Attributes are typed (`AttributeType`): string/number/enum/...; enum options are `AttributeOption`s; assignment to users is via `AttributeToUser`.
- `FilterSegment` is scoped (`FilterSegmentScope`: user/team/org/global) — a global segment is never writable by a non-admin.
- The audit sink is the single source of truth for "what happened" across all domains — every write should emit here.
- Feature flags are evaluated atomically per request; `feature-opt-in` lets a flag be user-controllable.

## API surface

- Public platform API v2 (NestJS-ish, ported to FastAPI): bookings, event types, slots, members, attribute endpoints — all scoped behind `PlatformOAuthClient` + `AccessScope`.
- Internal: `mint_api_key`, `revoke_api_key`, `get_feature_flag`, `set_attribute`, `evaluate_segment`, `emit_audit`, `record_feedback`.
- Agent/MCP tools: read-only platform introspection (`list_attributes`, `evaluate_segment`, `get_feature_flag`). Configuration writes (attributes, flags) are gated.

## Migration notes

- The public platform API (`apps/api/v2`) is a customer-facing contract — port surface-by-surface with backward-compat shims before removing TS endpoints.
- Audit emission needs to be wired from day one of each domain extraction; retrofitting audit is painful.
- `FilterSegment` expression evaluation must match the TS semantics for segment filters in `workflows`.

## Don't

- Don't let other domains write audit rows directly — go through this domain's audit emit.
- Don't allow global-scope segment writes without admin authorization.
- Don't expose `ApiKey` raw values after minting (show once).
