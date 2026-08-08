---
name: cloudflare-r2
description: >
  Design, implement, and integrate Cloudflare R2 object storage into the Calyphant
  FastAPI backend. Use this skill for any task involving R2 buckets, object uploads,
  downloads, presigned URLs, CORS configuration, public vs private bucket access
  patterns, or boto3/S3-compatible client setup. Triggers include: "set up R2",
  "upload to R2", "presigned URL", "private bucket", "public bucket", "object storage",
  "R2 bucket", "boto3 R2", "S3-compatible", or any feature where files, assets, or
  binary data need to be stored and served. ALWAYS use this skill before writing any
  R2-related code — access pattern and bucket visibility decisions precede implementation.
---

# Cloudflare R2 Skill

> Read this skill fully before touching any R2-related code.
> For API-level details, read the relevant file(s) from `refs/` as directed per section.

---

## Prime Directive: Access Pattern First

Every R2 integration decision flows from one question asked upfront:

```
Who needs to read this object — the backend only, or the browser directly?
```

This determines bucket visibility, URL strategy, and CORS requirements.
Do not write any code before this is answered for every bucket involved.

---

## Architecture: Bucket Topology Is Owned By Code, Not Config

Calyph-ant operates two distinct access patterns, keyed off a `BucketPurpose` enum defined
in `shared/storage.py`. **Config only holds R2 credentials and account access**
(`R2_ENDPOINT_URL`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` for S3-compatible object
operations; `R2_ACCOUNT_ID`, `R2_API_TOKEN` for Cloudflare REST API management calls, e.g.
reading the managed public domain) — **it has zero opinion on bucket names, which buckets
are public vs. private, or what a public bucket's URL is.** That topology (bucket names,
the purpose→bucket mapping, which purposes are public) is hardcoded in `shared/storage.py`.
A public bucket's actual URL is never configured either — it's fetched live from
Cloudflare and cached in-process (see Pattern B below). If you need to know what buckets
exist, read `shared/storage.py` or check the Cloudflare dashboard — never add a bucket
name or a public URL to `Settings`.

```python
# shared/storage.py
class BucketPurpose(str, Enum):
    BACKUPS = "backups"
    INVOICES = "invoices"
    NOTIFICATIONS_ARCHIVE = "notifications_archive"
    AVATARS = "avatars"

# calyphant-backups is exclusively the user-facing database backup system —
# never mix other data into it. Invoices/notification archives are internal,
# system-generated data and live in their own separate bucket instead.
_USER_BACKUPS_BUCKET = "calyphant-backups"
_INTERNAL_BUCKET = "calyphant-internal"
_PUBLIC_BUCKET = "calyphant-avatars"
```

Never mix the two patterns for the same purpose, and never mix user-facing backup data
with unrelated internal data just because both happen to be "private."

### Pattern A — Private Buckets (backend-mediated access)

Used for: backups, invoice PDFs, notification archives — anything that requires auth
before access. Purposes: `BACKUPS` (its own bucket, user backups only), `INVOICES` +
`NOTIFICATIONS_ARCHIVE` (share a separate internal bucket — both are system-generated,
neither is user backup data).

```
Frontend → POST /api/v1/storage/upload → FastAPI → R2 (put_object)
Frontend → GET  /api/v1/storage/url/{key} → FastAPI → presigned URL → Frontend → R2
```

- Bucket is **never** public
- Frontend **never** holds R2 credentials
- All reads go through a backend endpoint that generates a presigned URL
- Presigned URL lifetime: 15 minutes–1 hour depending on caller; `generate_presigned_url`
  defaults to 3600s
- Backend validates auth before generating any presigned URL

### Pattern B — Public Bucket (direct CDN access)

Used for: platform + custom avatars. Purpose: `AVATARS`.

```
Frontend → https://pub-<hash>.r2.dev/<key>   (direct, no backend involved)
Backend  → R2 (put_object / delete_object)    (writes still go through backend)
```

- Bucket is public via its managed r2.dev domain. That domain is a Cloudflare-assigned
  hash, never hand-typed or hardcoded — it's fetched live via the Cloudflare REST API
  (`GET .../buckets/{bucket}/domains/managed`, cached in-process) through
  `public_base_url_for`/`public_url_for` in `shared/storage.py`
- Reads bypass the backend entirely
- Writes and deletes always go through the backend
- CORS must be configured on this bucket for browser reads

> **Ref:** `refs/public-buckets.md`, `refs/cors.md`

---

## boto3 Client Setup

All R2 interaction goes through **`shared/storage.py`** — no domain imports boto3 directly.
It wraps boto3 with the S3-compatible endpoint and resolves the target bucket from a
required `purpose: BucketPurpose` argument on every operation.
**Read `refs/boto3.md` and `refs/authentication.md` before writing any client code.**

```python
# shared/storage.py
import boto3
from botocore.config import Config
from core.config import settings

def _get_client():
    return boto3.client(
        "s3",
        endpoint_url=settings.R2_ENDPOINT_URL,   # already the full https://<account_id>.r2.cloudflarestorage.com URL
        aws_access_key_id=settings.R2_ACCESS_KEY_ID,
        aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
        region_name="auto",
        config=Config(...),
    )
```

**Rules:**
- Never call `boto3.client` outside `shared/storage.py` — route through its public
  functions (`upload`, `download`, `delete`, `generate_presigned_url`, `object_exists`,
  `list_objects`, `R2MultipartStreamer`, `ensure_bucket_exists`), all of which take a
  `purpose: BucketPurpose` argument
- Credentials come from `settings` (environment) only — never hardcoded
- `region_name="auto"` is required for R2 — no real region exists
- Bucket names and public/private visibility live in `shared/storage.py`'s
  `_BUCKET_NAME_BY_PURPOSE` / `_PUBLIC_PURPOSES` — never in `Settings`

### Required environment variables (credentials/access only)

```
R2_ENDPOINT_URL=    # full S3-compatible endpoint URL, embeds the account ID
R2_ACCESS_KEY_ID=
R2_SECRET_ACCESS_KEY=

R2_ACCOUNT_ID=       # same account — used for Cloudflare REST API calls
R2_API_TOKEN=        # the R2 API token's raw value, used as a Bearer credential
                     # for REST API bucket management (e.g. reading the managed
                     # public domain) — NOT the same value as R2_SECRET_ACCESS_KEY,
                     # which is a SHA-256 derivation of this token
```

One account, one credential set, many buckets — this is not per-bucket credential
juggling. The single API token behind all of the above must be **Admin Read & Write,
account-scoped** so it covers both S3-compatible object/bucket operations and the REST
API management calls (`ensure_bucket_exists`, `public_base_url_for`). Never provision a
separate token per bucket or per purpose.

> **Ref:** `refs/authentication.md` for token generation and permission scopes.

---

## Operations Reference

All of these are real functions in `shared/storage.py` — call them, don't reimplement them.
Every one takes a required `purpose: BucketPurpose` argument that resolves the bucket.

### Upload

```python
from shared.storage import BucketPurpose, upload

key = f"avatars/users/{user_id}/{uuid4()}.webp"
await upload(key, file_bytes, purpose=BucketPurpose.AVATARS, content_type="image/webp")
# store this key in DB, never the full URL
```

**Rules:**
- Store the **key** in the database, never a presigned URL (URLs expire)
- `upload()` is capped at 5MB in-memory — use `R2MultipartStreamer` for larger payloads
- Set `content_type` explicitly on every upload
- Keys must be UUIDs or UUID-prefixed — never trust client-supplied filenames as keys

### Presigned URL Generation (Private Buckets Only)

```python
from shared.storage import BucketPurpose, generate_presigned_url

url = await generate_presigned_url(key, purpose=BucketPurpose.INVOICES, expires_in=900)
```

**Rules:**
- Only ever call this for private-bucket purposes (`BACKUPS`, `INVOICES`,
  `NOTIFICATIONS_ARCHIVE`) — the `AVATARS` purpose is public and should use
  `public_url_for(BucketPurpose.AVATARS, key)` instead, never a presigned URL
- Never cache presigned URLs server-side — generate fresh on every request
- Backend must verify the requesting user owns the resource before generating the URL

> **Ref:** `refs/presigned-urls.md` for signature mechanics and query parameter details.

### Delete

```python
from shared.storage import BucketPurpose, delete

deleted = await delete(key, purpose=BucketPurpose.AVATARS)
```

**Rules:**
- Always delete from R2 when the DB record is deleted — no orphaned objects
- Delete is a service-layer responsibility, not a route-layer one
- For bulk deletes, use `delete_objects` (up to 1000 keys per call) — not a loop of `delete()`
  (no bulk helper exists yet in `shared/storage.py`; add one there if a bulk-delete need
  arises rather than looping calls into a domain module)

> **Ref:** `refs/s3-api-compatibility.md` — verify `DeleteObjects` is supported before using it.

### List (Admin / Internal Use Only)

```python
from shared.storage import BucketPurpose, list_objects

async for obj in list_objects(prefix="backups/", purpose=BucketPurpose.BACKUPS):
    ...  # obj: {"key", "size", "last_modified"}
```

**Rules:**
- List operations are expensive — never call in a hot path
- `list_objects` already paginates internally via `list_objects_v2`'s paginator — consume
  the async generator, don't reimplement pagination
- Expose list endpoints to admins only — never to regular users

> **Ref:** `refs/limits.md` — check list operation rate limits before designing any bulk workflows.

### Bucket Creation

```python
from shared.storage import ensure_bucket_exists, ensure_all_buckets_exist

await ensure_all_buckets_exist()  # called on app startup, gated by
                                   # STARTUP_ENSURE_R2_BUCKETS_ENABLED
```

**Rules:**
- Idempotent — treats `BucketAlreadyOwnedByYou`/`BucketAlreadyExists` as success
- Requires the R2 API token to have **Admin Read & Write** scope; an Object-scoped token
  will get `AccessDenied` here even if it can read/write objects fine
- Never add a new bucket name directly in a domain module — add the purpose to
  `BucketPurpose` and `_BUCKET_NAME_BY_PURPOSE` in `shared/storage.py` first

---

## CORS Configuration

Required on any bucket the browser touches directly (public buckets, presigned URL targets).

Configure via Wrangler or dashboard — not in application code.

```json
[
  {
    "AllowedOrigins": ["https://app.calyph-ant.com"],
    "AllowedMethods": ["GET", "PUT", "HEAD"],
    "AllowedHeaders": ["Content-Type", "Content-Length"],
    "ExposeHeaders": ["ETag"],
    "MaxAgeSeconds": 3600
  }
]
```

**Rules:**
- Never use `"*"` for `AllowedOrigins` in production
- Include `PUT` only if the frontend uploads directly (public bucket pattern only)
- For private buckets accessed via presigned URLs, browsers still preflight — CORS is required

> **Ref:** `refs/cors.md` for full CORS configuration syntax and dashboard instructions.

---

## FastAPI Layer Placement

R2 operations belong in the **service layer**, not routes or repositories.

```
Route layer    → validates request, calls storage service
Service layer  → owns R2 calls, owns presigned URL generation, owns auth checks
Repository     → owns DB record for the object (key, owner, metadata)
```

```python
# Correct — service layer owns R2
class StorageService:
    async def get_download_url(self, db: AsyncSession, key: str, user_id: UUID) -> str:
        record = await storage_repo.get_by_key(db, key=key)
        if record is None or record.user_id != user_id:
            raise StorageAccessDeniedError(key=key)
        return await generate_presigned_url(key, purpose=BucketPurpose.BACKUPS)

# Wrong — route layer calls R2 directly
@router.get("/storage/{key}")
async def get_file(key: str, current_user: User = Depends(require_auth)):
    url = await generate_presigned_url(key, purpose=BucketPurpose.BACKUPS)  # ← no auth check, wrong layer
    return {"url": url}
```

---

## Error Handling

boto3 raises `botocore.exceptions.ClientError` for all S3/R2 errors.
Always catch and translate to domain exceptions at the service layer.

```python
from botocore.exceptions import ClientError

async def upload_object(...) -> str:
    try:
        ...
    except ClientError as e:
        code = e.response["Error"]["Code"]
        if code == "NoSuchBucket":
            raise StorageBucketNotFoundError(bucket=bucket)
        if code == "AccessDenied":
            raise StorageCredentialsError()
        raise StorageOperationError(operation="upload", cause=str(e)) from e
```

> **Ref:** `refs/error-codes.md` for the full list of R2 error codes and their meanings.

---

## Limits to Design Around

Before designing any storage feature, read `refs/limits.md`. Key constraints:

- Max object size (single-part): 5 GB
- Max object size (multipart): 5 TB
- Multipart required above: 100 MB recommended threshold
- Max keys per `delete_objects` call: 1000
- Max keys per `list_objects_v2` page: 1000

For large file uploads, use multipart. Do not attempt single-part uploads over 100 MB.

---

## Checklist Before Any R2 Feature

```
[ ] BucketPurpose picked (existing one, or a new one added to shared/storage.py) — not deferred
[ ] Access pattern matches the purpose's visibility (presigned URL for private, direct CDN for AVATARS)
[ ] R2 API token confirmed to have access to any newly-added bucket (dashboard-side, not code)
[ ] All shared/storage.py calls pass the correct purpose — never call boto3 directly from a domain
[ ] Keys are UUIDs — no user-supplied filenames used as keys
[ ] DB record stores the key, not the URL
[ ] Auth check runs before presigned URL generation
[ ] CORS configured if browser touches the bucket
[ ] ClientError caught and translated at service layer
[ ] Object deleted from R2 when DB record is deleted
[ ] Limits checked for any bulk or large-file operation
```

---

## Reference Files

Read these on demand — only when the section above points you to them:

- `refs/authentication.md` — API token generation, permission scopes
- `refs/boto3.md` — Python client configuration and usage examples
- `refs/presigned-urls.md` — URL signing mechanics, expiry, query parameters
- `refs/cors.md` — CORS configuration syntax and rules
- `refs/public-buckets.md` — Public bucket setup via custom domain
- `refs/create-buckets.md` — Bucket creation via dashboard or Wrangler
- `refs/upload-objects.md` — Single-part and multipart upload details
- `refs/s3-api-compatibility.md` — Which S3 operations R2 supports
- `refs/error-codes.md` — Full R2 error code reference
- `refs/limits.md` — Account, bucket, and object limits
