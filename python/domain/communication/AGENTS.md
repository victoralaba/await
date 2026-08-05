# Domain: Communication

> The speak-to-users layer: email, SMS, notifications, i18n.

## Overview

The supporting layer that turns domain events ("booking confirmed") into the actual messages users receive — email, SMS, in-app notifications. It owns the templates, the locale/i18n catalog, the rendering, the delivery adapters (Resend/SendGrid/Twilio-style), and per-user notification subscription preferences. This domain is the carrier — it carries messages from other domains, it does not initiate them.

## Originating TypeScript surfaces

- `packages/emails/`, `packages/sms/`, `packages/i18n/` (incl. `locales/en/common.json` per AGENTS.md), `packages/features/notifications/`, `packages/features/translation/`, `packages/features/eventTypeTranslation/` overlap (dialog content), `packages/features/VerifiedNumber`/`VerifiedEmail` overlap (provenance, in `platform`)
- Prisma: `NotificationsSubscriptions`, `ReminderMail` (lifecycle owned by `bookings`, render via this domain), `VerifiedEmail`, `VerifiedNumber`

## Scope

### What lives here

- **Email** — template authoring (`packages/emails`), render, send via provider adapter, per-user preference (`NotificationsSubscriptions`).
- **SMS** — `packages/sms`: send via provider, verified number provenance (`VerifiedNumber`), per-user subscription.
- **Notifications** — in-app notification generation and delivery, subscriptions, mark-read, digest aggregation.
- **i18n / locale** — `packages/i18n` catalogs (`locales/en/common.json` is the canonical English strings), locale negotiation, dialog/event-type name translation.
- **Reminder rendering** — `ReminderMail` content is composed here from booking context (the *scheduling* of reminders belongs to `bookings/workflows`).

### What does NOT live here

- *When* to send a reminder → `bookings`/`workflows`. This domain only renders and delivers.
- Booking report emails → triggered by `platform`, rendered here.
- Provider integrations (Twilio/SendGrid accounts) → configured in `integrations/`; this domain selects the configured provider.

## Key models & invariants

- Every user-facing string goes in the i18n catalog; never hard-code UI strings (per platform AGENTS.md rule).
- Notification subscriptions are user-controlled; a user unsubscribed from "booking confirmation email" must never receive it.
- `VerifiedEmail`/`VerifiedNumber` provenance gates which senders/numbers may be used — unverified senders are blocked, not warned.
- Reminder/SMS templates must support per-locale; missing-key fall-back is to English, then to a developer-visible "missing translation" marker (never empty).

## API surface

- Internal: `send_email`, `send_sms`, `render_email_template`, `emit_notification`, `get_notification_subscriptions`.
- Agent/MCP tools: usually none — agents don't send arbitrary emails/SMS under their own token. Where an agent legitimately notifies (e.g. a workflow agent step), it calls the workflow domain, which calls this one.

## Migration notes

- Port the i18n catalogs as-is (they are the canonical contracts the booking/email features reference).
- Provider-adapter routing must keep parity with TS before flipping over.
- Notification subscription semantics (unsubscribe links, digest windows) are compliance-sensitive.

## Don't

- Don't initiate messaging from here — it is a carrier, triggered by other domains.
- Don't hard-code user-facing strings.
- Don't send from unverified email/sms sources.
