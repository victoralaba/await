# Domain: Bookings

> The transactional core: a reservation, its lifecycle and seats.

## Overview

This is the largest and most central domain. A `Booking` is an actual scheduled meeting — a point in time, an event type referenced, the participants, the conferencing location, and a *lifecycle* (REQUESTED → CONFIRMED → CANCELLED / DECLINED / COMPLETED, plus RESCHEDULED). It carries seats, references to external calendars, attendees, payments, reminders, and audit. Every other domain exists to serve this one.

## Originating TypeScript surfaces

- `packages/features/bookings/` (the largest module), `packages/features/bookingReference/`, `packages/features/booking-audit/`, `packages/features/bookingReport/`, `packages/features/CalendarEventBuilder/`, `packages/features/conferencing/`, `packages/features/assignment-reason/`, `packages/features/reminders/` (with `ReminderMail`), `packages/features/noShow/`, `packages/features/handleMarkNoShow/`, `packages/features/SelectedSlots` overlap, `packages/features/links/`
- `packages/trpc/server/routers/viewer/bookings`
- Prisma: `Booking`, `Attendee`, `BookingReference`, `BookingSeat`, `BookingStatus`, `BookingDenormalized`, `Payment`, `ReminderMail`, `ReminderType`, `RRTimestampBasis`, `RRResetInterval`, `CancellationReasonRequirement`, `AssignmentReason`

## Scope

### What lives here

- **Booking lifecycle** — creation, confirmation, decline, cancellation (with reason, gated by `CancellationReasonRequirement`), reschedule, completion, no-show handling (`noShow`, `handleMarkNoShow`).
- **Allocation** — for round-robin event types, picking the actual host using the rotation policy (`RRResetInterval`/`RRTimestampBasis`), recording `AssignmentReason` for auditability.
- **Attendees & seats** — `Attendee` records, `BookingSeat` for capacity-managed event types.
- **References** — `BookingReference`: the cross-links to external calendar events, video conference rooms, CRM records; the stitching that ties a booking to its integrations.
- **Denormalized view** — `BookingDenormalized`: a flattened, query-optimized projection for dashboards/agent reads; must stay consistent with the canonical `Booking`.
- **Calendar event building** — `CalendarEventBuilder`: constructs the canonical calendar event payload used to write to external calendars and email/notifications.
- **Reminders** — `ReminderMail`/`ReminderType`: scheduled reminder dispatch.
- **Booking reports** — `BookingReport` (and `BookingReportReason`/`BookingReportStatus`): user-facing report/flag of booking issues.

### What does NOT live here

- The event type template → `events/`.
- Slot resolution / free-busy → `availability/`.
- External calendar *writes* → performed via `integrations/` (call `integrations.create_calendar_event`, store the resulting id in `BookingReference`).
- Video room creation → `integrations`.
- Payment processing → `billing` (booking references the `Payment`).

## Key models & invariants

- A `Booking` references an `EventType` (snapshot of relevant fields at booking time), a set of hosts (the allocation result for round-robin), and attendees.
- `BookingStatus` transitions are a state machine; only certain transitions are legal (e.g. CONFIRMED → CANCELLED, REQUESTED → CONFIRMED or DECLINED). Reschedule creates a reference to the prior booking, not an in-place mutation.
- Round-robin allocation is *fair over windows* — `RRResetInterval` (who's "first" again resets when) and `RRTimestampBasis` (last-assigned vs last-completed) define that window. Reproducing these exactly is the difference between fair and not.
- Cancellation reason is required-or-not per the event type's `CancellationReasonRequirement`; this domain enforces it.
- `BookingReference` is the integration seam — losing or duplicating a reference means a phantom external event or an orphan booking.
- `BookingDenormalized` updates must be transactional with the canonical `Booking`; it is a read model, never written by clients.

## API surface

- Internal: `create_booking`, `confirm_booking`, `reschedule_booking`, `cancel_booking`, `mark_no_show`, `get_booking`, `list_bookings`, `allocate_round_robin`.
- Agent/MCP tools: reading (`get_booking`, `list_bookings`, `get_participant_status`) is core. Writing (`propose_meeting`, `reschedule`, `cancel`, `add_to_waitlist`) is the **write-path agent surface** — always gated by `ai` policy, often requiring user confirmation, always audited.

## Migration notes

- Booking lifecycle + round-robin fairness is the highest-risk reimplementation in the whole project. Greenfield tests must cover every `BookingStatus` transition and every `RR*` window edge.
- `BookingReference` integrity is a data-corruption risk — keep the create-then-reference ordering exactly.
- `BookingDenormalized` consistency under concurrent writes is a real bug class; reproduce its update triggers.
- Reschedule must *reference* the prior booking, never mutate it in place; this is data-history-correctness.

## Don't

- Don't compute slots here — call `availability/`.
- Don't talk to calendar/video adapters directly — go through `integrations/` and persist `BookingReference`.
- Don't allow agents to bypass the policy/confirmation gate on writes.
- Don't write to `BookingDenormalized` from outside this domain's update path.
