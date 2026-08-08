# Domain: Agentic Platform (ai)

> The agent runtime, MCP surface, policy engine, memory — the AI tier of the platform.

## Overview

The `ai` domain is the **agentic platform**: it hosts agent conversations, exposes the rest of the platform to agents as a typed tool surface (MCP), enforces the **scoped-token, zero-trust, audit-every-write** policy that lets agents safely *act* (not just read), and gives agents persistent memory. It is the net-new domain — there is no Python predecessor; it's designed greenfield in Python because agent orchestration tooling here is genuinely the strongest.

This domain **does not own business data**. It owns *agent capability* — the runtime, the tools, the policy, the memory — and it brokers access to the other domains under tight authorization. Per the platform-wide rules (see `python/AGENTS.md`), agents never run under the user's raw credentials; they run under per-session scoped tokens minted by `identity/`.

This is also the natural first extraction in the strangler-fig migration (see `python/AGENTS.md`): it justifies Python on its own, has no TS equivalent to faithfully port, and doesn't disturb the booking core. **Build this first.**

## Scope

### What lives here

- **Agent runtime** — the orchestration layer that selects/loads an LLM, executes tool-call loops, supports multi-step + parallel tool calls, retries, and structured output. Framework-agnostic on the inside (swap providers/models), typed contract on the outside. Recommended substrate: a FastAPI service, an agent framework (OpenAI Agents SDK / Pydantic-AI / LangGraph) chosen for *testability + multi-step tool calling + determinism*, not hype.
- **MCP gateway** — exposes the platform's domains to agents (and to external MCP clients) as a typed **tool surface**. Each domain publishes its tool contract; this domain aggregates them, validates inputs/outputs, enforces authorization on every call, and audits. **MCP is the seam, not the runtime.**
- **OpenAPI export** — the same tool contracts exposed as typed REST/OpenAPI for external/programmatic agents. One contract, two transports.
- **Policy engine** — the zero-trust heart. For every tool invocation it answers: is this action permitted for this actor on this resource under these scopes, and does it require human confirmation? See *Policy model* below.
- **Memory** — per-user and per-org persistent memory (decisions, ongoing threads, stated preferences). Scoped, retention-managed, auditable, isolated per tenant.
- **Agent surfaces** — entry points where conversations originate: in-app chat, Slack/Teams, email, voice. Each surface authenticates the actor and translates messages to/from the runtime.
- **Composite skills** — coarse-grained, curated tool compositions ("negotiate meeting across 2 calendars", "find a slot that works for everyone", "onboard new hire"). These are the 10x UX layer; they wrap primitive domain tools.
- **NL workflow builder** — the natural-language interface that compiles "when <trigger>, do <x>" into a durable workflow (stored in `workflows/`), inspectable and revisable. Writing the workflow lives in `workflows/`; compilation + intent parsing lives here.

### What does NOT live here

- Any business data (bookings, schedules, hosts, attributes) — those stay in their domains; this domain only brokers access.
- Authorization *decisions* — made by `identity/`; this domain consumes them. It enforces, it doesn't decide.
- Credentials — agents never hold user credentials; they get scoped tokens.
- Direct adapter execution — agents' write tools instruct `integrations/`/`bookings/`/etc. and those domains perform the action and persist state.

## Policy model (the most important design decision in the platform)

The "(who, may-do, on-what, under-scopes, needs-confirmation)" gate runs around **every** tool call, read or write. Mechanically:

- **Actor** — the agent session, carrying a per-session scoped token minted by `identity/`. The token declares `AccessScope`s. The original user (whoever consented to the agent) is the *principal* the agent acts for.
- **Action** — the tool being invoked (`get_booking` vs `cancel_booking`).
- **Resource** — the target entity, resolved to an owning agent and tenant.
- **Decision** — permit / deny / **prompt for confirmation** / **escalate**. Confirmation means the agent must request the human principal's approval before executing; escalation means a higher-privilege approval is required.
- **Audit** — every gate decision and every executed action is written to the `platform` audit sink, tagged with actor, principal, action, resource, scopes, and the policy decision.

Confirmation gates are first-class: they are the trust lever that lets the agent genuinely act. Defaults:

- **Read tools**: auto-permit if within scope.
- **Write tools to the principal's own data**: permit-on-confirm for low-risk (reschedule own 1:1), escalate for high-risk (delete, batch operations).
- **Write tools touching others' org/team data, billing, identity**: always escalate; agent never autonomously crosses tenant or role boundaries.

## MCP / tool surface — shape

Tools are published per domain. The `ai` domain defines the meta-shape, validate, audit. A domain's `AGENTS.md` lists its tools; the canonical pattern:

```
tool: <domain>.<verb>_<noun>
input_schema: pydantic / JSON schema
output_schema: pydantic / JSON schema
requires_scopes: [...AccessScope]
confirmation: never | if_high_risk | always
audited: true   # always true
```

Read tools every domain publishes first; write tools gated. Cross-domain tools (composite skills) are *defined* here, *implemented* by composing domain tools — never by reaching into a domain's internals.

## Memory model

- **Per-actor scoping**: memory written for a session under principal P, org O is not readable by another session under principal Q.
- **Classes**: preferences (learned), ongoing threads (cross-session continuity), decisions, and ephemeral scratch (per-run). Each class has a retention policy (preferences: indefinite, scratch: until run ends).
- **Tenant isolation**: never cross-org memory.
- **Hygiene**: right-to-forget, per-class TTL, audit of read/write. Memory is a security surface as much as a feature.

## Key invariant

Agents do not bypass any domain's API enforcement. The MCP gateway calls domain service APIs; it does not touch domain models or tables directly. If an agent needs data a domain doesn't expose, the fix is to add a domain tool — not to grant the agent access.

## API surface

- Internal: `start_session`, `send_message`, `invoke_tool`, `end_session`, `set_memory`, `get_memory`, `list_skills`.
- The platform's external agent surfaces: in-app chat, Slack, email, voice — each maps to `start_session` + `send_message`.
- MCP/OpenAPI tool surface — described above.

## Migration / build notes

- **Build order** (dependency-first, from `python/AGENTS.md` agentic roadmap):
  1. Scoped-token model in `identity/` (the bedrock — without it this domain is unsafe).
  2. Read-only MCP surface + audit.
  3. Memory layer (build early — needed by everything from preference-learning onward).
  4. Write-path tools behind confirmation gates.
  5. Composite skills + calendar-graph reasoning.
  6. NL workflow builder + agent-driven workflows (with `workflows/`).
  7. Synthesis (pre/post meeting) — depends on the recording/transcript stack (or a partner for it).
  8. Agent app marketplace — vertical skill bundles (recruiting, sales, CS, health, education).
- Reuse the platform's existing event/audit infrastructure for agent audit — do not build a parallel audit sink.
- Start one surface (MCP read) to prove the contract; do not implement all surfaces at once.

## Don't

- Don't ever let an agent run under a user's raw credential — scoped tokens only.
- Don't let the runtime reach into other domains' models/tables — go through their tools/APIs.
- Don't skip the policy gate for reads "because they're harmless"; audit every access.
- Don't make composite skills into "AI glue code" — they are durable, versioned, test-covered tools, not prompt hacks.
- Don't store memory in a way that crosses tenant boundaries.
- Don't ship a write-path tool without a confirmation path designed in from day one.
