# Wappalyzer Project Instructions

## Authority and storage

- This file and every scoped `AGENTS.md` are canonical under `~/Projects/dotfiles/codex/projects/wappalyzer`. Workspace copies are symlinks declared in `agent-links.json` and managed by `scripts/manage-agent-links.js`; active skill discovery links are declared in `skill-links.json` and managed by `scripts/manage-skill-links.js`. Edit dotfiles sources, never symlink locations as independent copies.
- The workspace root is an aggregate directory, not a Git repository. Inspect, edit, validate, and commit from the owning repository such as `v5/`, `extension/`, `cli/`, `v4/apis-shared/`, `v4/apis/`, or `v4/frontend/`.
- Create worktrees per owning repository, never at the aggregate workspace root. For dependency propagation, use a clean worktree when ordinary parent changes would otherwise be affected.
- The nearest scoped `AGENTS.md` adds path-specific constraints. This root owns only cross-repository ownership, synchronization, authority, routing, and maintenance.
- Keep API credentials outside repositories. Wappalyzer test credentials belong in `~/.codex/secrets/wappalyzer-api.toml`.

## Canonical ownership

| Concern | Canonical source |
| --- | --- |
| Extension runtime, detection engine, technology definitions, and icons | `extension/` |
| CLI and browser crawler | `cli/` |
| Customer website, Workspace, shared UI, APIs, billing and services | `v5/` on `main`. Read `scopes/v5/AGENTS.md` even from a worktree. |
| Legacy shared API logic, AWS helpers, and extractor | `v4/apis-shared/` |
| Legacy API service packaging, infrastructure configuration, and deploy entrypoint | `v4/apis/` |
| Legacy website | `v4/frontend/` |
| `extract/` aliases | Content from `v4/apis-shared/`; aliases are not another source |
| Pinned dependencies | Edit canonical sources only. Replacement authority is limited to the legacy manifest below. |

- Do not patch `cli/wappalyzer`, `v4/apis/*/wappalyzer`, or `v4/apis/*/shared`. Make the change in the canonical repository and propagate its published commit.
- Keep `extract/shared.js`, `extract/linkedin.js`, `extract/diallingcodes.json`, and `extract/extract.js` byte-identical to their `v4/apis-shared/` sources. Symlink or hardlink identity is preferred where present, but content equality is the required invariant.

## Detection source synchronization

Extension and CLI upstream pushes can automatically publish validated pins and generated metadata to v5 `main`. Follow `v5/docs/decisions/2026-12-05-detection-source-updates.md`. Verify the updater, both gitlinks and `packages/contracts/src/detection-source.json` on the published revision. Check Detection sources CI separately from any runtime rollout. Never run legacy propagation against `v5/vendor`.

## Legacy dependency synchronization

- Canonical repositories are protected. Declared consumer submodule checkouts and their parent gitlinks are synchronization artifacts and may be reset, detached, or replaced to match the published canonical revision.
- Discard authority is strictly limited to consumer paths and their exact parent gitlinks declared by the `deploy-wappalyzer` dependency manifest. Never discard, absorb, commit, or stage unrelated changes in a canonical repository or ordinary parent files.
- Publish bottom-up: `extension` first; then any `cli` gitlink update; then every declared legacy parent that records `cli` or `v4/apis-shared`. A consumer must never point to an unpublished or branch-only commit.
- Use `$HOME/Projects/dotfiles/codex/skills/deploy-wappalyzer/scripts/sync-dependencies.mjs`. Run `--check` before and after propagation; after a canonical dependency is validated, committed, and pushed, use `--apply` as part of required delivery. The script may replace declared consumer dirt, but it stages only exact gitlinks or extractor-alias paths and never commits, pushes, or deploys.
- Commit and publish each dependency layer before propagating the next layer. Never use `git add -A` for propagation commits.
- Propagation is complete only when every declared consumer resolves to the intended published commit and the extractor alias audit passes. Once a canonical dependency change is committed and pushed, updating every declared consumer is part of delivery—not optional follow-up work.
- Remote publication and live deployment remain separate actions. A synchronized local checkout is not a deployed service.

## Authority

- Route all automated Codex writes to `wappalyzer/wappalyzer` through the `handle-wappalyzer-detection-issues` bot helper as `wappalyzer-contributions[bot]`. Keep the `— Codex` signature. Stop if unavailable, with no personal fallback.

Use the global scope and Git rules. In legacy skills, “Operate” means explicit authority for the requested live action. Routine implementation includes required dependency propagation, without PRs, issue mutations or releases. An issue URL alone requests inspection. Opening a PR alone does not authorize issue comments, labels or closure. A request to action a detection issue or process the backlog selects the corresponding issue lifecycle.

- Never deploy `v2`, or deploy a non-production stack capable of mutating a shared live resource, without explicit permission in the current task. Cognito-trigger services attached to the shared user pool are production-impacting at every stage.
- Existing `wappalyzer-v5-staff-*` CloudFormation stacks, S3 buckets, DynamoDB tables, and Lambdas are **live production** (historical preview names promoted in place, tagged `Environment=production`); treat them with explicit production authorization, never as a disposable preview or staging environment.
- Do not broaden authority because a workflow normally continues into another mode. Report the next step when it is not authorized.

## Routing

| Task | Canonical instructions |
| --- | --- |
| Technology research, definition changes, metadata, icons, and detection validation | `add-wappalyzer-technology` |
| Detection issue intake, classification, implementation, PRs, labels, comments, and closure | `handle-wappalyzer-detection-issues` |
| Workspace, public site and shared UI | `wappalyzer-v5-frontend` |
| v5 operations and deployment | `wappalyzer-v5-operations` |
| Legacy dependency propagation and v4 API/frontend deployment | `deploy-wappalyzer` |
| Mass-lookup status, operation, repair, and troubleshooting | `operate-wappalyzer-mass-lookup` |
| Extension readiness, preparation, and release | `release-wappalyzer-extension` |
| Crisp conversation inspection | `inspect-crisp-conversation` |

- Path invariants live in `scopes/<path>/AGENTS.md`. The local `runbooks/` cover legacy workflows. Use `v5/docs/cutover-playbook.md` and the owning v5 service for current operations. Verify mutable facts before use.
- A skill owns its workflow. Do not restate its detailed procedure in an `AGENTS.md` file.

## Instruction maintenance

- Add an instruction only when it is durable, non-obvious, recurring, and changes future work. Put enforceable behavior in tests or configuration first and retain only the concise invariant here.
- Keep one canonical statement per rule: path invariants in the nearest scoped `AGENTS.md`, task procedures in skills, mutable live state in runbooks, and incident history in Git history.
- Operational runbooks must state owner, verification status, source of truth, and a discovery command or method. Query generated IDs, revisions, schedules, quotas, and billing modes at execution time rather than treating prose as live state.
- Edit instruction and skill sources only under `~/Projects/dotfiles`. For authorized documentation work, validate, commit, and push only task-owned dotfiles changes under the global delivery rule. Deployment still requires explicit authority.
- Restore the repository’s starting branch when practical; never force an unrelated checkout back to `master`.
- Remove superseded copies in the same documentation change. Do not create permanent staging or legacy copies; use Git history as the archive.
