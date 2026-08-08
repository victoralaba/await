# Domain: Organizations & Tenancy

> The tenant boundary: teams, orgs, memberships, workspace settings.

## Overview

This domain defines the containers of users and resources — `Team`s, `Organization`s, and the workspace/managed-org tier. It owns the tenant boundary that every other domain's multi-tenancy depends on. A booking, an event type, a schedule always belongs to a user *and/or* a team *and/or* an org, and the rules about visibility, ownership, and inheritance live here.

## Originating TypeScript surfaces

- `packages/features/membership/`, `packages/features/organizations/` (if present), `packages/features/onboarding/`
- `packages/trpc/server/routers/viewer/{googleWorkspace}` and org-scoped admin routers
- Prisma: `Team`, `OrganizationSettings`, `ManagedOrganization`, `OrganizationOnboarding`, `Membership`, `MembershipRole`, `Profile`, `SecondaryEmail`, `WorkspacePlatform`, `PlatformBilling` (settings side)

## Scope

### What lives here

- **Teams & Organizations** — creation, hierarchy (orgs can contain teams), branding, slug/URL reservation.
- **Membership & roles** — adding/removing users, role transitions (OWNER/ADMIN/MEMBER/...), ownership transfer, leaving a team.
- **Organization settings** — `OrganizationSettings` defaults: org-wide event type settings, required fields, isomorphic brand, etc.
- **Onboarding** — `OrganizationOnboarding` state machine (provisioning → configured → activated); see the `onboarding` feature.
- **Managed organizations** — `ManagedOrganization` / `WorkspacePlatform` — the reseller/managed-workspace model where a top-level platform manages sub-orgs.
- **Profile** — user profile *within* a team/org (`Profile`), distinct from global `User` (in `identity`).
- **Secondary emails** — adding/verifying alternate emails that resolve to the same identity.

### What does NOT live here

- Global identity (`User`) → `identity/`.
- Authorization decisions (does this membership confer this permission?) → resolved with `identity/`.
- Billing tiers for the org → `billing/`.
- Admin panel UI/ops → `platform/` (this domain owns the *data*, the panel *reads* it).

## Key models & invariants

- A `Team` has an optional parent `Organization`; an `Organization` can be a `ManagedOrganization` under a `WorkspacePlatform`.
- `Membership` is the edge: `(User, Team, MembershipRole)`. Roles on this edge are scoped to the team, not global.
- `OrganizationOnboarding` is the central state record for a tenant's lifecycle; downstream features (billing, features flags) key off its state.
- Tenant isolation is enforced here and consumed everywhere: a query scoped to a team must never leak rows from another org.

## API surface

- Internal: `get_team`, `list_members`, `add_member`, `set_role`, `transfer_ownership`, `create_org`, `configure_org_settings`, onboarding state transitions.
- Agent/MCP tools: read-mostly (`get_team`, `list_members`, `get_org_settings`). Org mutations (adding members, role changes) are gated by `ai` policy and require confirmation for agent actors.

## Migration notes

- Membership edge semantics must survive the migration exactly — live `Membership` rows and their roles are a security invariant.
- `WorkspacePlatform`/`ManagedOrganization` is newer surface; verify its current TS behavior before reimplementing.
- Tenant isolation tests are a precondition for shipping any cross-tenant query path.

## Don't

- Don't allow cross-tenant reads via a non-scoped query by default — every team-scoped list must filter by `team_id`/`organization_id`.
- Don't mutate membership/role outside this domain (the agent layer calls these tools; it doesn't write membership directly).
