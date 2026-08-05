# Domain: Identity & Access

> Who you are, what you may do, under what scopes.

## Overview

Identity & Access is the trust root of the platform. Every other domain — and especially the **agent layer** — ultimately asks this domain two questions: "who is this?" and "may they do that?". Getting this domain right is the precondition for the zero-trust and enterprise-security goals; getting it wrong undermines everything built on top.

## Originating TypeScript surfaces

- `packages/features/auth/`, `packages/features/oauth/`, `packages/features/membership/`, `packages/features/users/`, `packages/features/profile/`
- `packages/trpc/server/routers/viewer/{auth, oAuth, me, users}`
- Prisma: `User`, `UserPassword`, `Session`, `Account`, `UserPermissionRole`, `MembershipRole`, `Membership`, `Team`, `IdentityProvider`, `VerificationToken`, `ResetPasswordRequest`, `SecondaryEmail`, `OAuthClient`, `OAuthClientType`, `OAuthClientStatus`

## Scope

### What lives here

- **Authentication** — credentials, OAuth/SSO login (`IdentityProvider` covers local, Google, SAML, etc.), session lifecycle, MFA, sessions in `Session`.
- **Identity** — `User`, `Profile`, `SecondaryEmail`, username/identity resolution, merge-link identity.
- **Authorization model** — the role graph: `UserPermissionRole` (global), `MembershipRole` (per-team/org), `Membership`, plus the **scoped-token** model that powers every non-human actor (integration apps, agents, service-to-service).
- **SSO & directory sync** — SAML SSO (enterprise), SCIM directory sync (`DSyncData`, `DSyncTeamGroupMapping`), delegation credentials (`DelegationCredential`, `DelegationCredential.ts` in app-store).
- **Platform OAuth** — `PlatformOAuthClient`, `PlatformAuthorizationToken`, `AccessToken`, `RefreshToken`, `AccessScope` — the OAuth2 server surface exposed by the **platform API** so third parties (and external agents) can act on behalf of a user with scoped consent.
- **Impersonation** — admin acting as a user, fully audited.

### What does NOT live here

- Team/org *settings* and onboarding → `organizations/`.
- The 152 integration apps themselves → `integrations/` (this domain only mints and validates the tokens they use).
- Agent runtime and policy → `ai/` (but the policy engine consumes *this* domain's authorization decisions and scopes).

## Key models & invariants

- **`User`** is the global identity. A user can belong to many `Team`s via `Membership` with a `MembershipRole`.
- **`UserPermissionRole`** is global (e.g. ADMIN). **`MembershipRole`** is per-membership (e.g. OWNER/ADMIN/MEMBER of a specific team).
- **Scoped tokens** are the universal currency: every integration app, every agent session, and every service-to-service call carries a token with `AccessScope`s, a `client_id` (`OAuthClient` or `PlatformOAuthClient`), and an audit trail.
- **SCIM invariant**: a directory sync run maps an external IdP group → a `Team`/`Membership` set. Mappings are idempotent and replayable; the `DSyncData` record is the source of truth for sync state per org.
- **Impersonation** is never silent — every impersonation session is flagged in audit and bounded in scope and time.

## API surface

- Internal service API: `authenticate`, `resolve_identity`, `authorize(token, action, resource)`, `mint_scoped_token`, `revoke_token`, `start_impersonation`, scim endpoints.
- The MCP/agent tool surface for this domain is intentionally minimal — agents consume *authorization decisions*, they don't grant them. There is no `grant_admin` tool.

## Migration notes

- Migrating NextAuth session semantics to a Python-managed session store is high-risk: existing live `Session` rows must keep validating. Phase 1 keeps NextAuth as the source of truth and mirrors sessions into Python.
- SAML/SCIM conformance is where enterprise security incidents live. Treat protocol conformance and signature verification as the security boundary, not as features.
- Never expose `credential.key`, raw tokens, or `UserPassword` hashes through any query or API — see platform-wide rule.

## Don't

- Don't scatter authorization checks across other domains; route them through this domain's `authorize(...)`.
- Don't allow integration apps or agents to act on raw user credentials — they always get scoped tokens.
- Don't ship SAML/SCIM without an explicit conformance test suite and audit of every group/membership mutation.
