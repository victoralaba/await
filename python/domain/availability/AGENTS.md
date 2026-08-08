# Domain: Availability & Scheduling

> When time is free or busy, across schedules, calendars, OOO, travel.

## Overview

This domain answers "when is X free?" for any actor (user, team, set of round-robin hosts). It owns the user's working-hour `Schedule`/`Availability`, the calendar busy-time aggregation that overlays it, and the exception surfaces (OOO, travel, holidays). The booking engine and the agent's "find a slot" tool both depend on this domain's scheduling resolver.

## Originating TypeScript surfaces

- `packages/features/availability/`, `packages/features/schedules/`, `packages/features/slots/`, `packages/features/holidays/`, `packages/features/ooo/`, `packages/features/travelSchedule/`, `packages/features/selectedCalendar/`, `packages/features/busyTimes/`, `packages/features/selectedSlots/`, `packages/features/timezone/`, `packages/features/cityTimezones/`
- `packages/trpc/server/routers/viewer/{availability, slots, holidays, ooo, travelSchedules, calVideo}`
- Prisma: `Schedule`, `Availability`, `SelectedCalendar`, `OutOfOfficeEntry`, `OutOfOfficeReason`, `UserHolidaySettings`, `TravelSchedule`, `HolidayCache`, `SelectedSlots`

## Scope

### What lives here

- **Schedules** — `Schedule` (a named working-hours + availability template) and `Availability` (the per-day time blocks within a schedule, with date overrides).
- **Slot generation** — `slots`: the resolver that, given an event type + hosts + a date range, produces candidate free slots. This is the heart of the booking flow.
- **Busy-time aggregation** — overlays host schedules with their connected calendar busy times (`SelectedCalendar` → `CalendarCache`/`busyTimes`).
- **Out of office** — `OutOfOfficeEntry` + `OutOfOfficeReason`: declinable "I'm away" with reason codes, automatic absence on the booking page.
- **Travel schedule** — `TravelSchedule`: I'm in a different timezone between dates — the candidate slots shift accordingly.
- **Holidays** — `HolidayCache`, `UserHolidaySettings`: public holidays by locale, applied on top of working hours.
- **Selected slots (hold)** — `SelectedSlots`: a temporary hold on a slot before a booking is confirmed, to prevent double-booking during the form-fill window.
- **Timezone reasoning** — base timezone resolution + travel overrides, surfaced via `timezone`/`cityTimezones`.

### What does NOT live here

- The `EventType` configuration these schedules are referenced by → `events/` (but the resolver takes an event type as input).
- The booking itself + its lifecycle → `bookings/`.
- The calendar adapters backing `SelectedCalendar` → `integrations/` (this domain consumes the busy-time data they provide).

## Key models & invariants

- A `Schedule` belongs to a user (or team) and has an ordered list of `Availability` day-blocks (one per weekday) plus date overrides for one-off working days.
- Slot resolution must compose: working hours ∩ (busy times from all `SelectedCalendar`s) \ (OOO ∪ travel-shifted ranges ∪ holidays). Order matters; subtle bugs here mean over/offering every time.
- `SelectedSlots` is a short-lived reservation, *not* a booking — it must expire and never survive a booking confirmation/failure mismatch.
- The resolver must be timezone-correct: a 9–5 schedule with a `TravelSchedule` override in another tz must produce slots *in the travel tz*, presented in the viewer's tz.

## API surface

- Internal: `get_schedule`, `list_schedules`, `resolve_slots(event_type, hosts, range, viewer_tz)`, `set_selected_slot`, `clear_selected_slot`, `get_busy(user, range)`.
- Agent/MCP tools (the agent's core read path): `check_availability(event_type, attendees, range)`, `find_slots(...)`, `get_schedule`. These are the workhorses behind "find a slot that works for everyone" and negotiation.

## Migration notes

- Slot resolution correctness is the highest-risk reimplementation: the TS logic has years of edge-case fixes (DST boundaries, all-day events, recurrence-series busy blocks, OOO that auto-declines).
- Reproduce the calendar-busy aggregation semantics against the same cache source before trusting slot output.
- `SelectedSlots` semantics (TTL, concurrency safety) must be byte-equivalent or double-bookings appear.

## Don't

- Don't compute "free/busy" in the booking domain — call this domain's resolver. Emoji here means correctness here.
- Don't assume a single timezone — always resolve via the user's schedule tz ± travel overrides.
- Don't let calendar-busy reads bypass the cache; the resolver is the contract, the cache is the implementation.
