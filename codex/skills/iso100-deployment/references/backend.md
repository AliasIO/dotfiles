# Protected backend

Start with `docs/backend-migration.md`, the latest applicable release receipt and the current workflow in `scripts/backend/deploy.py`. Determine the actual package owner, active aliases, deployed hashes and rollback versions. Use the protected inventory under `~/.iso100/backend`. Keep secrets and recovery records out of Git.

Reproduce the live baseline before applying reviewed changes. Preserve production-only fixes. If reproduction differs, reconcile the delta before proceeding. Inspect `npm run backend:status` and the relevant prepare and qualification commands with the intended state directory. Keep `pin.json` private (0600). Qualify changed packages and renderer samples, review the generated change set and verify artifact provenance. A plain checkout build may omit live fixes.

Follow the applicable release plan and dependency order, including workers before API where required. Verify each live alias, package hash, health response, queue state, alarms and recent error or throttle counts. Accept the release only against its verified evidence. If interrupted, use the recorded state and readback to identify the next safe step. Keep recovery within the authorized scope.
