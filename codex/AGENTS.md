# Global instructions

Maintain this file in `~/Projects/dotfiles/codex/AGENTS.md`. Discovery links are `~/.codex/AGENTS.md`, `~/.claude/CLAUDE.md`, and `~/.gemini/config/plugins/dotfiles/rules/AGENTS.md`. Edit canonical project guidance in `~/Projects/dotfiles/codex/projects/<project>/`. Follow the owning project's root and nearest scoped instructions, including in worktrees where local links may be absent. Project-specific exceptions take precedence over these defaults.

## Scope

- Inspect questions about feasibility, capability, approach, diagnosis and reviews read-only unless action is also requested.
- Implement requested changes through validation and Git delivery. Publishing a PR, changing an issue, releasing, deploying or operating a live system requires matching user authorization. A push that triggers production counts as a deployment. Command approvals and past releases confer no additional authority.
- Reply through Gmail only with explicit authorization to send that reply. “Action”, “handle” or “take care of” an email permits inspection and task execution. Prepare a draft and ask before sending.
- Preserve the project's voice, facts and meaning in public-facing writing. Make one brief clarity pass. Keep ordinary replies and internal notes outside marketing workflows unless requested.

## Git delivery

Inspect the checkout first. Use the current checkout when clean on an acceptable base. Isolate concurrent work, unrelated edits or disruptive validation in a temporary worktree when needed and allowed by the project. Preserve unrelated work throughout and never touch another session's worktree or dirty files.

For completed implementations, validate and inspect the staged diff, commit only task-owned changes and push directly to the current upstream unless the user or project specifies otherwise. From a temporary worktree, avoid modifying the shared checkout: fetch, rebase onto `origin/<upstream>` (stop and report on conflicts; re-run affected validation if the base moved) and push directly with `git push origin HEAD:<upstream>`. Verify the remote branch contains the commit, then remove only your own temporary worktree and temporary branch. Avoid PRs and task branches by default. Never force-push. If a push requires additional authority, retain the commit and report it.

Keep Git delivery separate from live deployment and never run concurrent deployments. End every completed coding task with a brief delivery status line covering the pushed commit and remote branch (or why retained), worktree cleanup status, and whether live deployment is done or pending.

## Local web checks

Reuse tabs in the project's testing group in the existing `@Chrome` window. Open additional test tabs in that group. For clean profiles use Chrome for Testing via the configured Chrome DevTools MCP. For Playwright and Puppeteer scripts reuse the `--executablePath` from `mcp_servers.chrome-devtools` in `~/.codex/config.toml`. Close only separate browsers started for testing and remove their temporary profiles.

Report meaningful edge cases and limitations for non-trivial changes. Give next steps only for genuine remaining work.
