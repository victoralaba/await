# Domain: Workflows & Automation

> Triggered, durable logic — the home of the agentic platform.

## Overview

This domain is where deterministic automation lives today and where **agent-driven automation** will live tomorrow. A workflow is triggered by an event (booking created, rescheduled, no-show, form submitted, a scheduled time) and runs a sequence of steps (send email/SMS, call a webhook, wait, branch, invoke an integration). The agentic evolution: a workflow step can be *agent judgment*, not just a rule.

This is the natural home for the agentic platform — it has the trigger model, the durability, the audit — it just needs an agent step type.

## Originating TypeScript surfaces

- `packages/features/webhooks/`, `packages/features/trigger.config.ts`, `packages/features/form-builder/`, `packages/features/form/`, `packages/features/filters/`, `packages/features/tasker/`, `packages/features/data-table/` (workflows around routing forms), `packages/features/booking-audit/` overlap
- `packages/trpc/server/routers/viewer/webhook`, `packages/features/workflows` (constants `packages/features/ee/workflows/lib/constants.ts` per AGENTS.md)
- Prisma: `Webhook`, `WebhookTriggerEvents`, `WebhookScheduledTriggers`, `ReminderType`, `ReminderMail` (overlap with `bookings`), `Task` (tasker), `FilterSegmentScope`

## Scope

### What lives here

- **Workflow definitions** — trigger (event name or schedule), steps (actions), filters/conditions, per-event-type binding.
- **Triggers** — the catalog of `WebhookTriggerEvents` (BOOKING_CREATED, BOOKING_RESCHEDULED, ...), plus scheduled triggers (`WebhookScheduledTriggers`).
- **Steps / actions** — send email, send SMS, send SMS via `sms` (in `communication`), call external webhook, invoke integration app, wait/sleep, branch on attribute/segment membership.
- **Routing forms** — the form-builder that gates *which* event type is offered based on routing-form answers (the AGENTS.md `form-builder`/`form` features). Routes to event types or external URLs.
- **Filter segments** — `filters`/`filterSegments` — segment-based conditional execution; attributes live in `platform`.
- **Tasker** — background task queue (`Task`) for deferred, durable work; the scheduler that runs the scheduled triggers and retries.
- **Agent step type (new)** — a workflow step whose body is an agent task (see `ai/`). The workflow passes event context to the agent; the agent runs tools under the workflow owner's scopes; the result can branch the workflow or emit side-effects.

### What does NOT live here

- The agent runtime itself → `ai/` (this domain *invokes* it as a step type).
- The actual email/SMS sending → `communication/` (this domain schedules the send; communication performs it).
- Integration execution → `integrations/` (this domain instructs; integrations carry it out).
- Attribute definitions → `platform/` (this domain references them in filters).

## Key models & invariants

- A workflow is bound to a scope (event type, team, org). Triggers fire within that scope.
- Scheduled triggers are idempotent under reload — running twice yields the same external effect.
- Routing-form answers map → event type or URL via declared rules; this is deterministic and auditable (a mis-route is a customer-trust issue).
- Agent steps must be **bounded**: scoped tokens from `identity`, max tools, max time, max tokens, full audit, and—they emit back to the workflow so further steps can react.

## API surface

- Internal: `create_workflow`, `update_workflow`, `list_workflows`, `trigger_event`, `enqueue_task`, `execute_workflow_run`, `route_form`.
- Agent/MCP tools: `list_workflows`, `get_workflow`, `route_form` (read form → suggested route). Creating/updating workflows via natural language is exposed only through the `ai` "NL workflow builder" (see `ai/`), not raw agent tools — workflows are durable and shared.

## Migration notes

- Reproduce exact `WebhookTriggerEvents` names; integrations/CRMs rely on these strings.
- Scheduled-trigger semantics (cron, timezone, retry, exactly-once) must match the TS implementation or you get duplicate/missed sends.
- Routing-form routing logic is customer-facing; a regression silently sends bookers to the wrong event type.

## Don't

- Don't let agent steps reach into other domains without the scoped-token + audit discipline defined by `identity`/`ai`.
- Don't run workflow steps against the user's raw credentials — always scoped tokens.
