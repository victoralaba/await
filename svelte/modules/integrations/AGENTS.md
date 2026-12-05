# Module: Integrations (integrations)

> App store browsing, connect/disconnect flows for calendars, video, CRM, payments.

## Overview

Frontend module for the `integrations` domain. It renders and drives the backend contract owned by [`python/domain/integrations/AGENTS.md`](../../../python/domain/integrations/AGENTS.md). It owns screens, components and client state, and no business rules.

## Scope

### What lives here

- Routes, components and state for the screens described above.
- Thin API wrappers over the generated client for this domain's endpoints.
- Form validation for UX only. The server remains authoritative.

### What does NOT live here

- Business rules, permissions decisions and persistence (those belong to `python/domain/integrations`).
- Another module's components or state. Use its public exports.

## Contract consumed

See [`svelte/docs/contracts/integrations.md`](../../docs/contracts/integrations.md).

## Status

Not started. Add specs under `specs/` using the templates before implementing.
