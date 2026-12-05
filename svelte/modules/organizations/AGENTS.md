# Module: Organizations (organizations)

> Workspace, team, org and membership management screens.

## Overview

Frontend module for the `organizations` domain. It renders and drives the backend contract owned by [`python/domain/organizations/AGENTS.md`](../../../python/domain/organizations/AGENTS.md). It owns screens, components and client state, and no business rules.

## Scope

### What lives here

- Routes, components and state for the screens described above.
- Thin API wrappers over the generated client for this domain's endpoints.
- Form validation for UX only. The server remains authoritative.

### What does NOT live here

- Business rules, permissions decisions and persistence (those belong to `python/domain/organizations`).
- Another module's components or state. Use its public exports.

## Contract consumed

See [`svelte/docs/contracts/organizations.md`](../../docs/contracts/organizations.md).

## Status

Not started. Add specs under `specs/` using the templates before implementing.
