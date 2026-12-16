---
name: wappalyzer-v5-operations
description: Inspect Wappalyzer v5 production health, plan or perform an authorized release, migration, recovery or rollback, and verify the affected services. Use for v5 operations, including historically staff-prefixed resources. Ordinary implementation and local checks use project instructions.
---

# Wappalyzer v5 operations

Use the owning v5 checkout. Status, diagnosis and planning are read-only. Treat existing `wappalyzer-v5-staff-*` resources as production. Never infer permission from preview naming or former preview approvals. Scope each operation to the user's request. Respect dispatch-only instructions.

## Establish ownership

Read the relevant section of `docs/cutover-playbook.md` and current handover evidence. Check the actual serving route, active writer and deployed revision. Use `AWS_PROFILE=wappalyzer` and `AWS_REGION=us-east-1` unless the service specifies otherwise. Before mutation confirm the expected account (normally `655295072299`), region, intended non-root principal and physical targets from STS and current stack outputs. Stop the affected mutation on mismatch.

| Target | Start here |
| --- | --- |
| Alerts and availability | `infrastructure/operations/README.md`, live alarms and the deployed route |
| Workspace, identity, billing or customer email | `infrastructure/identity`, current hosting template, service tests and live configuration |
| Public site | `apps/site` and the public build and redirect section of the cutover playbook |
| API, catalog and crawlers | `infrastructure/public_api` and `docs/decisions/2026-12-05-detection-source-updates.md` |
| Imports, integration or writer transition | `docs/migration.md`, service importer and per-owner receipts |

## Release and recovery

1. Identify the exact validated revision (pushed to `origin/main` before releasing), approved surfaces, current artifact hashes, parameters, writers and rollback point. Confirm no concurrent deployment is running across sessions. Check related queues and error rates. Keep secrets and private exports out of Git and output.
2. Inspect the current service entrypoint and its tests. Review generated change sets, replacements, permission changes and config preservation before execution. Use a dry run for imports. Reconcile counts and exceptions against receipts. Historical cutover steps are evidence, never a sequence to replay automatically.
3. Apply only the authorized delta. Keep existing writer fences in place. Hold unresolved owners separately. Distinguish uploading a package from updating the serving function, alias, image or distribution. For detection changes verify source pins, generated metadata, and matching release provenance across the catalog/API, Watchlist runtime and public crawler. Daily crawls inherit the public image.
4. Follow the requested rollout to a terminal result with bounded backoff. Read back the live revision and compare it with the intended one. Verify representative routes without triggering charges, customer emails or jobs. Check errors, queues and alarms against the baseline.
5. On failure inspect actual state and partial effects before retry. Stop on ambiguous ownership, duplicate side-effect risk or an unexpected change set. Use the verified rollback point only within recovery authority. Never reopen v4 public access as an implicit rollback.

Report what was published, deployed (live revision vs. `origin/main`) and verified, any remaining exceptions and the evidence behind them. A recurring monitor requires a separate request.
