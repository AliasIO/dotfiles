# Wappalyzer v5

This repository owns the customer website, Workspace, hosted APIs, billing and data services. Use the current upstream (normally `origin/main`). For a worktree or nested checkout read the shared project rules in `~/Projects/dotfiles/codex/projects/wappalyzer/AGENTS.md`.

- Existing `wappalyzer-v5-staff-*` resources are live production. Preview-era deployment permission and compatibility shortcuts have expired. Protect existing users, balances, integrations, stored schemas and public API contracts. A deployment or production mutation needs explicit authority for the affected operation.
- Use v5-owned resources and migrated data. Never introduce v4 application fallbacks or shared writers. Preserve the private migration paths still required by `docs/cutover-playbook.md`. Verify remaining dependencies against current handover evidence before retiring anything.
- Build features in the real application. Use local fixtures for development, with no test-only pages or labels in customer flows. Treat Hosted mode as live even on localhost.
- For `apps/site`, `apps/workspace` and `packages/ui` use `$wappalyzer-v5-frontend`. Keep API contracts in `packages/contracts` and public API specifications in `packages/public-api`. Check clients and producers together for contract changes.
- For operations use `$wappalyzer-v5-operations`. Consult the matching infrastructure code, tests and current release evidence. Historical staff-preview examples in documentation do not establish the current environment.
- Treat `vendor/extension` and `vendor/cli` as independently pinned inputs. Follow `docs/decisions/2026-12-05-detection-source-updates.md`. Never patch submodules or generated catalog files directly. The legacy dependency helper has no authority over these paths.
- Select tests from `package.json`, affected modules and `.github/workflows`. Distinguish local checks, remote CI, deployed revision and live verification.
