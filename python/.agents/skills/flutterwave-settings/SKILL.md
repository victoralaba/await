# SKILL: Flutterwave Settings

## Scope

This skill covers **card-only payments** for the Calyph-ant billing domain using the Flutterwave v4 API.
Supported currencies: `USD` (global) and `NGN` (Nigerian users).
Use cases: one-time checkout **and** recurring subscriptions (tokenization flow).

This skill does NOT cover mobile money, bank transfer, USSD, or any other payment method.

---

## Reference Files

After running `fetch_flutterwave_docs.py`, these local files are the source of truth.
Never hallucinate API shapes — read these files:

| Topic | Local Path |
|---|---|
| Card payments flow | `flutterwave_docs/docs/card.md` |
| Encryption (AES-GCM) | `flutterwave_docs/docs/encryption.md` |
| Authentication (OAuth2) | `flutterwave_docs/docs/authentication.md` |
| Webhooks | `flutterwave_docs/docs/webhooks.md` |
| Idempotency | `flutterwave_docs/docs/idempotency.md` |
| Errors | `flutterwave_docs/docs/common-errors.md` |
| Create customer | `flutterwave_docs/reference/customers_create.md` |
| Retrieve customer | `flutterwave_docs/reference/customers_get.md` |
| Create payment method | `flutterwave_docs/reference/payment_methods_post.md` |
| Retrieve payment method | `flutterwave_docs/reference/payment_methods_get.md` |
| Create charge | `flutterwave_docs/reference/charges_post.md` |
| Update charge (auth) | `flutterwave_docs/reference/charges_put.md` |
| Retrieve charge | `flutterwave_docs/reference/charges_get.md` |

---

## Environments

| Environment | Base URL |
|---|---|
| Sandbox | `https://developersandbox-api.flutterwave.com` |
| Production | `https://api.flutterwave.com` (verify in dashboard) |

OAuth token endpoint (both environments):
`https://idp.flutterwave.com/realms/flutterwave/protocol/openid-connect/token`

---

## Authentication

v4 uses **OAuth 2.0 client credentials**. There is NO static API key — tokens expire in **10 minutes**.

```python
# Required env vars
FLW_CLIENT_ID=...
FLW_CLIENT_SECRET=...
FLW_ENCRYPTION_KEY=...   # base64-encoded AES key from dashboard
FLW_WEBHOOK_SECRET=...   # HMAC-SHA256 secret hash
```

Token must be refreshed **at least 60 seconds before expiry**. Build a token manager — do not fetch a new token on every request.

Required headers on every request:
```
Authorization: Bearer {access_token}
Content-Type: application/json
X-Trace-Id: {unique_uuid_per_request}
X-Idempotency-Key: {unique_uuid_per_operation}
```

---

## Encryption

All card fields must be encrypted with **AES-256-GCM** before sending. Never send raw card data.

Fields that must be encrypted:
- `card_number` → `encrypted_card_number`
- `expiry_month` → `encrypted_expiry_month`
- `expiry_year` → `encrypted_expiry_year`
- `cvv` → `encrypted_cvv`
- PIN (if PIN auth model) → `encrypted_pin`

Each encrypt call shares the same `nonce` (12-char alphanumeric, randomly generated per payment method creation). The nonce is sent **plaintext** alongside the encrypted fields.

```python
# Python implementation (from encryption.md)
import base64, secrets, string
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

class AESEncryptor:
    def __init__(self, encryption_key: str):
        self.aes_key = base64.b64decode(encryption_key)

    @staticmethod
    def generate_nonce(length: int = 12) -> str:
        chars = string.ascii_letters + string.digits
        return ''.join(secrets.choice(chars) for _ in range(length))

    def encrypt(self, plain_text: str, nonce: str) -> str:
        nonce_bytes = nonce.encode()
        aes_gcm = AESGCM(self.aes_key)
        cipher_text = aes_gcm.encrypt(nonce_bytes, plain_text.encode(), None)
        return base64.b64encode(cipher_text).decode()

    def encrypt_card(self, card_number: str, expiry_month: str,
                     expiry_year: str, cvv: str) -> dict:
        nonce = self.generate_nonce()
        return {
            "nonce": nonce,
            "encrypted_card_number": self.encrypt(card_number, nonce),
            "encrypted_expiry_month": self.encrypt(expiry_month, nonce),
            "encrypted_expiry_year": self.encrypt(expiry_year, nonce),
            "encrypted_cvv": self.encrypt(cvv, nonce),
        }
```

A `422 CLIENT_ENCRYPTION_ERROR` means the card fields are malformed or improperly encrypted.

---

## One-Time Payment Flow

Four sequential steps. Do not skip or reorder.

### Step 1 — Create or Retrieve Customer

`POST /customers` — only `email` is required, but collect `name` and `phone` when available.

Returns: `customer.id` (e.g. `cus_X0yJv3ZMpL`) — store against your `BillingSubscription`.

For returning users: `GET /customers/{id}` to confirm they exist before charging.

### Step 2 — Create Payment Method

`POST /payment-methods` — submit encrypted card fields + nonce.

```json
{
  "type": "card",
  "card": {
    "encrypted_card_number": "...",
    "encrypted_expiry_month": "...",
    "encrypted_expiry_year": "...",
    "encrypted_cvv": "...",
    "nonce": "abc123xyz012"
  }
}
```

Returns: `payment_method.id` (e.g. `pmd_wlVhaYmkl2`) — store this for recurring use.

### Step 3 — Create Charge

`POST /charges`

```json
{
  "reference": "{your_unique_tx_ref}",
  "currency": "USD",
  "amount": 49.00,
  "customer_id": "cus_X0yJv3ZMpL",
  "payment_method_id": "pmd_wlVhaYmkl2",
  "redirect_url": "https://app.calyph-ant.com/billing/confirm"
}
```

`reference` must be unique per transaction. Use a UUID. This is your idempotency anchor.

### Step 4 — Handle Auth Model

The charge response includes `next_action` — always read it and branch:

| `next_action.type` | What to do |
|---|---|
| `redirect_url` | Redirect user to `next_action.redirect_url.url` (3DS / VBVSECURECODE) |
| `requires_additional_fields` | Collect AVS address fields, `PUT /charges/{id}` with `authorization.type: "avs"` |
| `requires_pin` | Collect encrypted PIN, `PUT /charges/{id}` with `authorization.type: "pin"`, then handle `requires_otp` |
| `requires_otp` | Collect OTP, `PUT /charges/{id}` with `authorization.type: "otp"` |
| *(absent)* | No auth needed — proceed to verification |

After 3DS redirect, Flutterwave POSTs to your `redirect_url` with the result.

---

## Recurring Payments (Subscriptions)

For Calyph-ant subscription billing: store `payment_method_id` after the first charge.
On renewal, charge with `recurring: true` — no auth model is triggered.

```json
{
  "reference": "{new_unique_ref}",
  "currency": "USD",
  "amount": 49.00,
  "customer_id": "cus_X0yJv3ZMpL",
  "payment_method_id": "pmd_wlVhaYmkl2",
  "recurring": true
}
```

No re-encryption. No auth step. Fire and verify via webhook.

---

## Webhook Verification

All transaction outcomes arrive via webhook. Do not trust the payload without verifying the signature.

```python
import hmac, hashlib, base64

def verify_flutterwave_webhook(raw_body: bytes, signature: str, secret: str) -> bool:
    expected = hmac.new(
        secret.encode(), raw_body, hashlib.sha256
    ).digest()
    expected_b64 = base64.b64encode(expected).decode()
    return hmac.compare_digest(expected_b64, signature)
```

Signature is in the `flutterwave-signature` request header.

After signature passes — **always re-query** `GET /charges/{id}` and verify:
- `status == "succeeded"`
- `amount` matches your order
- `currency` matches your order
- `reference` matches your stored tx ref

Only then provision access / confirm subscription.

### Key Webhook Events

| Event type | Meaning |
|---|---|
| `charge.completed` | Payment succeeded — provision value |
| `charge.failed` | Payment failed — notify user |

Respond `200` within **60 seconds**. Hand off to Celery immediately; never do heavy work inline.

Webhook retries: **3 attempts**, **30-minute intervals** if no `200` received.

---

## Idempotency

- Every `POST` must include a unique `X-Idempotency-Key` header.
- The `reference` field on a charge is your business-level idempotency key.
- Sending the same `reference` twice will NOT create a duplicate charge — Flutterwave returns the original result.
- Store `reference` in your `BillingSubscription` or checkout intent before calling the API. If the call fails, you can retry with the same reference safely.

---

## Error Handling

| Code | Meaning |
|---|---|
| `422 CLIENT_ENCRYPTION_ERROR` | Card fields not encrypted correctly |
| `401` | Token expired or invalid — refresh OAuth token |
| `409` | Idempotency conflict — duplicate `X-Idempotency-Key` with different body |
| `400` | Bad request shape — check required fields |

Always log `X-Trace-Id` you sent — required when raising issues with Flutterwave support.

---

## Testing

Use the `X-Scenario-Key` header in sandbox to simulate auth models:

```
X-Scenario-Key: scenario:auth_3ds&issuer:approved
X-Scenario-Key: scenario:auth_pin&issuer:approved
X-Scenario-Key: scenario:auth_avs&issuer:approved
X-Scenario-Key: scenario:no_auth&issuer:approved
X-Scenario-Key: scenario:no_auth&issuer:declined
```

See `flutterwave_docs/docs/testing.md` for the complete scenario key list.

---

## Calyph-ant Integration Checklist

Before going live:

- [ ] `AESEncryptor` initialised from encryption key env var
- [ ] Token manager implemented with auto-refresh at T-60s
- [ ] `customer_id` stored on user record after first payment
- [ ] `payment_method_id` stored for recurring billing
- [ ] All `POST` requests include `X-Idempotency-Key`
- [ ] `reference` stored in DB **before** charge API call
- [ ] Webhook endpoint verifies `flutterwave-signature` before processing
- [ ] Webhook handler re-queries charge before provisioning
- [ ] Celery task handles webhook async — endpoint returns `200` immediately
- [ ] Webhook retries handled idempotently (check existing status before acting)
- [ ] Sandbox tested with all auth model scenario keys