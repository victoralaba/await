# Domain: Billing & Credits

> Money in, money out, credits, plan tiers, metering.

## Overview

This domain owns the financial state of the platform: payments collected per booking, credits as a pre-paid metering token, platform/organization billing tiers, and the per-usage model for the platform API. It is the ledger, not the payment processor (that's `integrations/`). The agent layer will want **metered usage** tools (tokens spent, agent runs, recordings) — those metering events get recorded here.

## Originating TypeScript surfaces

- `packages/features/credits/`, `packages/features/payments/`, `packages/features/platform-oauth-client/` overlap, `packages/features/stripe` portions
- `packages/trpc/server/routers/viewer/payments`
- Prisma: `CreditBalance`, `CreditPurchaseLog`, `CreditExpenseLog`, `CreditType`, `CreditUsageType`, `Payment`, `PaymentOption`, `BillingPeriod`, `BillingMode`, `PlatformBilling`, `PlatformBilling` overlap with `organizations`

## Scope

### What lives here

- **Credits** — `CreditBalance` per user/org, `CreditPurchaseLog` (purchases) and `CreditExpenseLog` (usage), `CreditType` (monthly/recurring/top-up), `CreditUsageType`.
- **Payments (ledger)** — the `Payment` record per paid booking, status (`PaymentOption`), link to the booking, link to the integration adapter that charged.
- **Planning & tiers** — `BillingPeriod`, `BillingMode`, `PlatformBilling`: per-org billing config, plan tier, overage policy.
- **Metering (extension for agents)** — usage events recorded against an org/credit balance: agent runs, tokens, recordings, transcription minutes, MCP tool calls. The agent runtime emits these; this domain is the sink and the dedup boundary.

### What does NOT live here

- The actual charge against Stripe/PayPal/BTCPay → `integrations/` (this domain owns the *Payment* record; integrations perform the charge and update it).
- Org *settings* → `organizations/` (this domain owns the *billing* row for the org).

## Key models & invariants

- Credits are append-only on expense: every decrement is a `CreditExpenseLog` row with a reason and an idempotency key; never a raw balance update.
- `Payment` lifecycle mirrors the booking: refund / partial refund is a state transition with audit; never delete a `Payment`.
- Metering events must be idempotent (an agent run reported twice must not double-charge credits) — the idempotency key is per-run.

## API surface

- Internal: `get_balance`, `purchase_credits`, `spend_credits(reason, amount, idem_key)`, `record_payment`, `refund_payment`, `record_usage_event`, `get_usage`.
- Agent/MCP tools: read-only (`get_balance`, `get_usage`). Writes (`purchase_credits`, emit usage) are system calls only — agents do not directly manipulate billing.

## Migration notes

- The credit ledger is small but extremely correctness-sensitive: any drift means real money. Reproduce `CreditExpenseLog` invariants exactly, including idempotency keys.
- `Payment` records tied to live bookings must not change shape mid-migration; keep charge id resolution to the integration adapter.

## Don't

- Don't decrement `CreditBalance` directly — always append a `CreditExpenseLog`.
- Don't charge cards from here — go through `integrations/` and write back the `Payment`.
- Don't give agents a `spend_credits` tool.
