# Module: Availability (availability)

> Schedules, calendars, out-of-office, travel, free/busy views.

## Overview

Frontend module for the `availability` domain. It renders and drives the backend contract owned by [`python/domain/availability/AGENTS.md`](../../../python/domain/availability/AGENTS.md). It owns screens, components and client state, and no business rules.

## Scope

### What lives here

- Routes, components and state for the screens described above.
- Thin API wrappers over the generated client for this domain's endpoints.
- Form validation for UX only. The server remains authoritative.

### What does NOT live here

- Business rules, permissions decisions and persistence (those belong to `python/domain/availability`).
- Another module's components or state. Use its public exports.

## Contract consumed

See [`svelte/docs/contracts/availability.md`](../../docs/contracts/availability.md).

## Status

Not started. Add specs under `specs/` using the templates before implementing.
