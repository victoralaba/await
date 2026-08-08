# Domains — Index

Each subfolder is a **bounded domain** with its own `AGENTS.md` describing it in fullness. Read a domain's `AGENTS.md` before working in it. The parent `python/AGENTS.md` defines cross-cutting contracts.

| Folder | One-line mental model |
|---|---|
| `ai/` | The agent runtime, MCP surface, policy engine, memory. Net-new; build first. |
| `identity/` | Who you are, what you may do, under what scopes. Trust root. |
| `organizations/` | The tenant boundary: teams, orgs, memberships, workspace settings. |
| `events/` | The catalog of bookable things: rules, hosts, locations, scheduling shape. |
| `availability/` | When time is free or busy, across schedules, calendars, OOO, travel. |
| `bookings/` | The transactional core: a reservation, its lifecycle and seats. |
| `integrations/` | 150+ external adapters (calendars, video, CRM, payments) behind one seam. |
| `workflows/` | Triggered, durable logic — the home of the agentic platform. |
| `billing/` | Money in, money out, credits, plan tiers, metering. |
| `platform/` | Ops, rate limits, audits, reports, deployments, the public platform API. |
| `communication/` | The speak-to-users layer: email, SMS, notifications, i18n. |
