# Archived GitHub Actions — Remaining Workflows

This directory archives the GitHub Actions workflows that remain in `.github/workflows/` after the Node/TypeScript backend removal. It is a reference for the Python backend migration.

- **Archive source:** `.github/workflows/`
- **Count:** 32 workflows
- **Archived:** copies of each file are stored alongside this document in `python/archive/github-actions/`.

> During the backend conversion to Python, these workflows were assessed. The 18 backend-specific workflows (Prisma, NestJS API v2, Vitest, `pr.yml`, and the 10 `/api/cron/*` schedulers) were **removed**. The remaining 32 below were **kept** because they are either language-agnostic CI automation, frontend-only, or repository/community automation. Their scheduled/business logic (the 10 cron jobs) is slated to be reimplemented as Python scheduled tasks (e.g. Celery Beat / APScheduler).

---

## Catalog

Legend:
- **Trigger** — the event(s) that start the workflow.
- **Python impact** — whether/how the workflow changes once the backend is Python.

### Core CI orchestrator

#### `all-checks.yml`
- **Name:** All checks
- **Trigger:** `merge_group`, `workflow_dispatch`
- **What it does:** Merge-group/manual gate. Orchestrates `lint`, `atoms-production-build`, `production-build-without-database`, `integration-tests`, and the E2E suites (`e2e`, `e2e-app-store`, `e2e-embed`, `e2e-embed-react`). A final `required` job fails the run if any of those complete as `failure`, `skipped`, or `cancelled`.
- **Python impact:** **Rewire.** This is the surviving CI orchestrator (replaced `pr.yml`). It must ultimately point at the new Python jobs (pytest, ruff/mypy, Alembic migration check) once those exist.

### Reusable checks

#### | `lint.yml`
- **Trigger:** `workflow_call`
- **What it does:** Runs `yarn lint`. Language-agnostic-ish; currently lints the JS/TS repo.
- **Python impact:** Extend with `ruff`/`mypy` once the Python backend lands.

#### | `atoms-production-build.yml`
- **Trigger:** `workflow_call`
- **What it does:** Cached production build of the `@calcom/atoms` npm package.
- **Python impact:** None — frontend package, unchanged by the backend conversion.

#### | `production-build-without-database.yml`
- **Trigger:** `workflow_call`
- **What it does:** Cached production build of the Next.js web app (database-independent section).
- **Python impact:** None — frontend/app build; the DB-independent part survives.

#### | `integration-tests.yml`
- **Trigger:** `workflow_call`
- **What it does:** Runs integration tests against a Postgres:18 and Mailhog service.
- **Python impact:** Rewire — currently runs `VITEST_MODE=integration yarn test`. Needs a pytest-equivalent once the backend is Python.

### E2E test suites (Playwright)
All are `workflow_call`; they run sharded/augmented Playwright tests against the deployed app and upload artifacts. **Python impact:** their fixtures/API targets must be re-pointed at the Python backend, but the UI-testing concept survives.

- **`e2e.yml`** — Sharded Playwright E2E suite.
- **`e2e-api-v2.yml`** — Checks breaking changes + sharded E2E for API v2.
- **`e2e-app-store.yml`** — Playwright E2E for the app store.
- **`e2e-atoms.yml`** — Playwright E2E for the atoms package.
- **`e2e-embed.yml`** — Playwright E2E for embed core + booking flow.
- **`e2e-embed-react.yml`** — Playwright E2E for embed React + booking flow.

### E2E reporting pipeline (agnostic report plumbing)
These are language-agnostic artifact handling and survive as-is.

- **`merge-reports.yml`** — Merges Playwright blob reports from shards into a single HTML report.
- **`publish-report.yml`** — Publishes the merged HTML report to the `test-results-2` gh-pages and comments the link on the PR.
- **`e2e-report.yml`** — On **"All checks"** failure (or manual), orchestrates merging + publishing the HTML report.
- **`cleanup-report.yml`** — On PR close/merge, deletes that branch's published HTML reports.
- **`cleanup.yml`** — On branch deletion, deletes the branch's report directory from the gh-pages repo.

### Frontend performance & publishing
- **`nextjs-bundle-analysis.yml`** — Records Next.js bundle-size stats and uploads them as artifacts. **Trigger:** `workflow_call`, `workflow_dispatch`, `push` to `main`.
- **`nextjs-bundle-analysis-annotation.yml`** — Compares bundle size vs base branch and comments on the PR. Frontend-only.
- **`changesets.yml`** — On push to `main`, opens a versioning PR or publishes changed packages to npm. **Trigger:** `push` to `main`. Frontend package publishing (keep only if frontend packages are still released to npm).
- **`i18n.yml`** — On push to `main`, runs lingo.dev AI to sync translations and open a PR. Frontend-only.

### Performance / release infra (language-agnostic)
- **`performance-tests.yml`** — On release (or manual), runs k6 smoke/load/stress/spike tests against the deployed HTTP API. Language-agnostic by design; keep and point at the Python deployment. **Trigger:** release, `workflow_dispatch`.
- **`release-docker.yaml` — ** On `v*` tags, builds and pushes the Docker image to DockerHub. The workflow itself is language-agnostic; the Dockerfile must be rebuilt for the Python app. **Trigger:** `push` tags, `workflow_dispatch`.
- **`draft-release.yml`** — Manual, authorized users draft a GitHub release with a given version. Release tooling, language-agnostic. **Trigger:** `workflow_dispatch`.
- **`post-release.yml` — On tag push, force-pushes `main` → `production`. **Trigger:** `workflow_dispatch`, `push` tags.

### PR / repository / community automation (agnostic)
- **`run-ci.yml`** — On the `run-ci`/`ready-for-e2e` label added by a maintainer, cancels and re-runs the `all-checks.yml` workflow.
- **`labeler.yml`** — Auto-labels PRs by path rules and copies labels from linked issues. **Trigger:** `pull_request_target`, `workflow_dispatch`.
- **`semantic-pull-requests.yml`** — Validates PR titles follow Conventional Commits and comments on violations. **Trigger:** `pull_request_target`.
- **`pr-welcome-bot.yml`** — Posts a welcome comment on new PRs from external contributors. **Trigger:** `pull_request_target` (opened).
- **`on-changes-requested.yml` — On a "changes requested" review, uploads the PR number artifact to feed `re-draft.yml`. **Trigger:** `pull_request_target` (review submitted).
- **`re-draft.yml`** — On "Changes Requested" completion, converts the PR back to draft. **Trigger:** `workflow_run` (Change Requested ... completed).
- **`cron-stale-issue.yml` — Daily: marks issues stale after 60d and PRs stale after 7d, closes stale PRs after 14d. Repository hygiene, repo-issues/PRs-only. Also `cron-stale-issue.yml` — survives because it is repo automation, not backend.
- **`cache-clean.yml`** — On PR close, deletes that PR's GitHub Actions caches. Housekeeping.

## Summary

| Category | Workflows | Kept because |
|---|---|---|
| CI orchestrator | `all-checks.yml` | Surviving merge-group gate (rewired from `pr.yml`). |
| Reusable checks | `lint`, `production-build-without-database`, `atoms-production-build`, `integration-tests` | Frontend build + lint/tests, or to be re-pointed at Python jobs. |
| E2E suites | `e2e`, `e2e-api-v2`, `e2e-app-store`, `e2e-atoms`, `e2e-embed`, `e2e-embed-react` | UI coverage still needed (re-point at Python API). |
| Report pipeline | `merge-reports`, `publish-report`, `e2e-report`, `cleanup-report`, `cleanup` | Language-agnostic artifact plumbing. |
| Frontend perf/publishing | `nextjs-bundle-analysis`, `nextjs-bundle-analysis-annotation`, `changesets`, `i18n` | Frontend-only. |
| Release/perf infra | `performance-tests`, `release-docker`, `draft-release`, `post-release` | Language-agnostic deployment/tooling. |
| PR/repo automation | `run-ci`, `labeler`, `semantic-pull-requests`, `pr-welcome-bot`, `on-changes-requested`, `re-draft`, `cron-stale-issue`, `cache-clean` | Repo/community automation, backend-agnostic. |

## Net migration notes
- **Remove now** (done in `.github/workflows/`): `pr.yml`, `check-types.yml`, `check-prisma-migrations.yml`, `unit-tests.yml`, `api-v2-unit-tests.yml`, `api-v2-production-build.yml`, `security-audit.yml`, `setup-db.yml`, and the 10 cron schedulers (`cron-*`).
- **Re-implement in Python:** the 10 removed cron jobs (booking reminders, change-timezone, SMS/WhatsApp/email reminders, webhook triggers, app meta sync, downgrade users, monthly digest, SMS price checks) as Celery Beat / APScheduler tasks.
- **Rewire, not just keep:** `all-checks.yml`, `integration-tests.yml`, the 6 E2E suites, `lint.yml`, `release-docker.yaml` — otherwise they silently go stale against a Python backend.