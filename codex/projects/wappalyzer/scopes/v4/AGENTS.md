# Legacy Wappalyzer v4

Use v4 for specifically identified legacy maintenance and remaining dependencies. Default customer-facing fixes to v5. Check `v5/docs/cutover-playbook.md` in the Wappalyzer workspace before changing ownership, routes or writers. Preserve private password migration, verified email, bulk crawl and Prospeo dependencies until their individual retirement gates are verified. Never restore public v4 access or start a second writer as an incidental repair.

Consult the matching legacy runbook under `~/Projects/dotfiles/codex/projects/wappalyzer/runbooks/`. Verify mutable values at execution time. Use `$deploy-wappalyzer` for authorized legacy rollouts. A v4 frontend master push still triggers its deploy workflow.
