# Global instructions

Maintain this file in `~/Projects/dotfiles/codex/AGENTS.md`. The discovery link is `~/.codex/AGENTS.md`. Edit canonical project guidance in `~/Projects/dotfiles/codex/projects/<project>/`. Follow the owning project's root and nearest scoped instructions, including in worktrees where local links may be absent. Project-specific exceptions take precedence over these defaults.

## Scope

- Inspect questions about feasibility, capability, approach, diagnosis and reviews read-only unless action is also requested.
- Implement requested changes through validation and Git delivery. Publishing a PR, changing an issue, releasing, deploying or operating a live system requires matching user authorization. A push that triggers production counts as a deployment. Command approvals and past releases confer no additional authority.
- Reply through Gmail only with explicit authorization to send that reply. “Action”, “handle” or “take care of” an email permits inspection and task execution. Prepare a draft and ask before sending.
- Preserve the project's voice, facts and meaning in public-facing writing. Make one brief clarity pass. Keep ordinary replies and internal notes outside marketing workflows unless requested.

## Git delivery

Inspect the checkout first. Use the current checkout on an acceptable base. Isolate unrelated edits, concurrent work or disruptive validation in a temporary worktree when needed and allowed by the project. Preserve unrelated work throughout.

For completed implementations, validate and inspect the staged diff, commit only task-owned changes and push directly to the current upstream unless the user or project specifies otherwise. Verify the remote branch contains the commit. Avoid PRs and task branches by default. Never force-push. Integrate isolated work into the original delivery branch and clean up temporary worktrees only after safe transfer, publication or explicit discard. If a push requires additional authority, retain the commit and report it.

## Local web checks

Reuse tabs in the project's testing group in the existing `@Chrome` window. Open additional test tabs in that group. For clean profiles use Chrome for Testing via the configured Chrome DevTools MCP. For Playwright and Puppeteer scripts reuse the `--executablePath` from `mcp_servers.chrome-devtools` in `~/.codex/config.toml`. Close only separate browsers started for testing and remove their temporary profiles.

Report meaningful edge cases and limitations for non-trivial changes. Give next steps only for genuine remaining work.
