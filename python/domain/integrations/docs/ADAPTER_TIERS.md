# Adapter tiers — what to keep, reduce, or cut

Decision doc for scoping the `integrations/` domain during the Python rewrite. The TypeScript origin ships ~150 adapters under `packages/app-store/`. Most are long-tail: they cost schema surface, credential-vault surface, OAuth maintenance, and security review with near-zero usage. These tiers decide what the Python port actually ships.

Ground truth: `packages/app-store/*/config.json` and `packages/app-store/*/_metadata.ts` (name + `category`).

## Tier 1 — Product-core (keep)

One calendar, one conferencing, one payment is the functional floor. This set covers ~90% of real users.

| Type | Adapters |
|---|---|
| Calendar | `googlecalendar`, `office365calendar`, `caldavcalendar`, `ics-feedcalendar` |
| Video | `zoomvideo`, `googlevideo` (Meet), `dailyvideo` (Cal Video, self-hostable) |
| Payment | `stripepayment`, `mock-payment-app` (dev/test) |

Automation/API (webhooks + workflows) live in `workflows/`, not the app store — always kept.

## Tier 2 — Segment-dependent (keep only if a target market needs it)

If this is a generic scheduling platform, keep at most one row here for compatibility. If picking a niche, drop the rest.

| Segment | Adapter |
|---|---|
| CRM (SMB) | `hubspot` |
| CRM (enterprise) | `salesforce` |
| Non-US payments | `paypal` |
| Crypto / fintech | `alby`, `btcpayserver`, `hitpay` |
| MS-heavy orgs | `office365video` (Teams), `exchange*` |
| Automation (no-code) | `make` or `n8n` (most users just use webhooks) |
| China market | `feishucalendar`, `larkcalendar` |
| Zoho user base | `zohocalendar`, `zohocrm`, `zoho-bigin` |

## Tier 3 — Cut (low value / long-tail)

### Duplicate video conferencing (~20 to drop)
Keep only Tier 1. Cut: `webex`, `whereby`, `tandemvideo`, `huddle01video`, `sirius_video`, `sylapsvideo`, `shimmervideo`, `mirotalk`, `eightxeight`, `dialpad`, `nextcloudtalk`, `facetime`, `skype`, `element-call`, `vimcal`, `roam`, `salesroom`, `riverside`, `demodesk`, `ping`, `horizon-workrooms`.

### Analytics trackers (keep one, drop ~6)
Keep `ga4` or `posthog`. Cut: `matomo`, `plausible`, `umami`, `fathom`, `metapixel`, `gtm`.

### Duplicate / regional calendars
Merge `exchange2013calendar` + `exchange2016calendar` + `exchangecalendar` into one if Exchange is kept at all. Cut `applecalendar` unless the sync cost is justified (device-heavy users only).

### Messaging apps
`telegram`, `whatsapp`, `signal`, `discord` — reminders already run through email/SMS in `communication/`; cut unless chat-native reminders are a product goal.

### Marketing / misc fluff
`giphy`, `qr_code`, `weather_in_your_calendar`, `wipemycalother`, `cron` (Notion Calendar), `raycast`, `amie`, `basecamp3`, `deel`, `attio`, `closecom`, `pipedrive-crm`, `intercom`, `linear`, `wordpress`, `framer`, `dub`.

### Payments long-tail
`paypal` if Stripe covers the target; keep `mock-payment-app` for tests.

## Caveats

- These are **capability files**, not runtime cost until installed — but each kept adapter adds `App` metadata, `Credential` schema, OAuth handlers, and security-review surface.
- Removing adapters means pruning their config-key schemas too (`apps.schemas.generated.ts` / `apps.keys-schemas.generated.ts` — regenerate via app-store-cli, never hand-edit).
- `_metadata.ts` flags matter: `isOAuth` / `delegationCredential` (Google, MS) are the adapters that touch the zero-trust delegation layer in `python/integrations/`.
- AI voice agents (`retell-ai`, `synthflow`, `elevenlabs`, `telli`, `millis-ai`, `bolna`, `monobot`, `greetmate-ai`, `chatbase`) were not tiered here — they overlap the `ai/` domain. Decide those in `ai/`, not this file.
