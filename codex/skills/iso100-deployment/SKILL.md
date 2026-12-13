---
name: iso100-deployment
description: Inspect or plan ISO100 releases and perform explicitly authorized protected backend, Studio or Marketing deployments. Use for rollout verification and recovery. Excludes ordinary local builds and customer portfolio publishing.
---

# ISO100 deployment

Read the ISO100 root instructions and the relevant reference for each requested target. Treat requests for status, readiness or diagnosis as read-only. Deploy only surfaces explicitly authorized in this request. Never publish or roll back a customer portfolio for verification. Renderer updates reach existing sites on their next publish.

- [Backend](references/backend.md) covers API, jobs, workers and renderer packages.
- [Studio](references/studio.md) covers the authenticated static application.
- [Marketing](references/marketing.md) covers public marketing pages.

Confirm the exact revision and approved delta. For a coordinated or pinned release use the protected workspace, plan and per-target ledger in `scripts/backend/static_release.py`. Never bypass a pending or partial ledger with a standalone script. Reconcile the last completed step against live hashes before resuming. Keep recovery evidence private and outside Git.

Use `AWS_PROFILE=iso100 AWS_REGION=us-east-1`. Verify `aws sts get-caller-identity --profile iso100` against the project account and assumed role before any AWS mutation. Check the production distribution and target bindings before publishing. Verify live content after invalidation completes. Report release status per target, any untested authenticated flows and remaining customer HTML impact. Confirm the sweep described in `docs/deployment-cleanup.md` ran for completed deployments, including one-off pinned releases. Run `npm run backend:cleanup -- --apply` from the canonical checkout when the workflow hasn't already done so. A cleanup warning is distinct from rollout failure.
