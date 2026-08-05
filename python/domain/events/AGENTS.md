# Domain: Event Types

> The catalog of bookable things: rules, hosts, locations, scheduling shape.

## Overview

An Event Type is the *definition* of a bookable offering — its length, scheduling type (single, round-robin, collective, managed), who hosts it, where it happens, what fields the booker must fill in, and the policies around reschedule/cancel. It is the template; a `Booking` (in `bookings/`) is an instance of it. This domain owns the catalog and the rules; the booking engine consumes them.

## Originating TypeScript surfaces

- `packages/features/eventtypes/`, `packages/features/host/`, `packages/features/eventTypeTranslation/`, `packages/features/hash-link` (hashed links)
- `packages/trpc/server/routers/viewer/eventTypes`
- Prisma: `EventType`, `Host`, `HostGroup`, `HostLocation`, `CalVideoSettings`, `VideoCallGuest`, `EventTypeCustomInput`, `EventTypeCustomInputType`, `SchedulingType`, `PeriodType`, `CreationSource`, `EventTypeAutoTranslatedField`, `EventTypeTranslation`, `InstantMeetingToken`

## Scope

### What lives here

- **Event Type CRUD & configuration** — `EventType`: length, slug, buffer, scheduling type, period, hidden/visible, booking window, requires confirmation, recurring, seats (`BookingSeat` capacity).
- **Hosts & host groups** — `Host`, `HostGroup`: round-robin pools, collective hosts, managed/owner-locked hosts, per-host `HostLocation`.
- **Custom booking fields** — `EventTypeCustomInput` with `EventTypeCustomInputType` (text/number/bool/select/phone/...): the form the booker fills out.
- **Scheduling shape** — `SchedulingType` (ROUND_ROBIN, COLLECTIVE, MANAGED, ...), `PeriodType` (rolling/fixed/range), `CreationSource`.
- **Locations & conferencing config** — per-event-type location preferences and the `CalVideoSettings`/`VideoCallGuest` toggles.
- **Translation & metadata** — `EventTypeTranslation`, `EventTypeAutoTranslatedField` — per-locale name/description and auto-translated fields.
- **Hashed / instant links** — `hashed-link` short links + `InstantMeetingToken` for instant "book right now" flows.
- **Cancellation reason requirement** — `CancellationReasonRequirement` (the setting the spec in `specs/cancellation-reason-requirement` is building): mandatory for both, host only, attendee only, optional.

### What does NOT live here

- The actual booking instances → `bookings/`.
- When a host is actually free → resolved by `availability/` using the schedules these event types reference.
- Conference adapters (Zoom/Google Meet/...) → `integrations/`; this domain only stores the *preference* and asks `integrations/` to produce the actual meeting.

## Key models & invariants

- An `EventType` has zero-or-more `Host`s (direct) or a `HostGroup`; hosts can be `User`s, `Team`s, or both via `MembershipSites`.
- `SchedulingType` fundamentally changes booking semantics: round-robin picks one host (with a rotation policy — `RRResetInterval`/`RRTimestampBasis`), collective requires *all* hosts free, managed is fixed to a host list.
- `EventTypeCustomInput` order and required-ness are part of the contract — bookers depend on the field order.
- `EventTypeTranslation` must stay in sync with the default-locale `EventType`; stale translations are surfaced as "auto-translated, possibly outdated."
- Cancellation/reschedule policies on the event type gate the booking's lifecycle transitions in `bookings/`.

## API surface

- Internal: `get_event_type`, `list_event_types`, `create/update_event_type`, `set_hosts`, `manage_custom_inputs`, `resolve_translation`.
- Agent/MCP tools: `list_event_types`, `get_event_type`, `get_event_type_hosts`, `find_event_type_by_slug`. Write tools (`create_event_type`, `update_event_type`) are gated — event types are durable configuration; agent mutation requires confirmation.

## Migration notes

- The `SchedulingType` branch logic is *the* core complexity inherited by `bookings/`; preserve the exact enum values and round-robin semantics.
- `RRResetInterval`/`RRTimestampBasis` carry subtle "when does rotation reset" rules — these must be reproduced exactly or round-robin fairness silently breaks.
- Translations and auto-translation fields are large surface; treat the i18n contract as authoritative.

## Don't

- Don't reimplement booking-allocation logic here — that belongs in `bookings/` consuming these definitions.
- Don't mutate `EventType` shape without considering live `Booking`s that reference it (a snapshot of relevant fields is taken at booking time).
