# Global Instructions

Keep global Codex guidance intentionally minimal. This file is canonical at `$HOME/Projects/dotfiles/codex/AGENTS.md` and is symlinked to `$HOME/.codex/AGENTS.md`; edit the dotfiles source, not the discovery link.

Project instruction hierarchies live under `$HOME/Projects/dotfiles/codex/projects/<project>/`. Root and scoped `AGENTS.md` files are symlinked into the corresponding workspace paths, where the nearest scoped file adds narrower constraints.

Treat requests that ask only about feasibility, capability, or approach as read-only. Do not change files or external state unless the user also explicitly asks to implement or perform the action.

For routine local web app checks, use `@Chrome` to reuse tabs in the project's testing tab group in the user's existing Chrome window. Open any additional test tabs in that group. Use Chrome for Testing through the configured Chrome DevTools MCP when a check needs a clean profile. For Playwright or Puppeteer scripts, reuse the Chrome for Testing executable configured by `--executablePath` under `mcp_servers.chrome-devtools` in `$HOME/.codex/config.toml`. Close only the separate browser instances started for testing and remove any temporary test profiles when finished.

Never send a reply to an email through Gmail unless the user has explicitly authorized sending that reply. Requests to "action," "handle," or "take care of" an email authorize inspection and task execution, but not sending a reply; prepare a draft and ask for approval instead.

For public-facing writing, preserve the project’s voice, verified facts and intended meaning, and make a brief final clarity pass. Keep ordinary assistant responses and internal notes outside marketing-copy workflows unless explicitly requested.

For Git work, use the current checkout when it is clean and on an acceptable base. Prefer a task-specific worktree when isolation is needed because of unrelated changes, branch requirements, concurrent work, or potentially disruptive validation. A worktree does not broaden authority. Remove a temporary worktree only after its changes are safely transferred, published, or explicitly discarded.

For every completed implementation task in a Git repository, commit all requested changes and push them directly to the current upstream branch unless the user says otherwise. Do not leave requested work uncommitted or unpushed. Stage only task-related files, run relevant validation before committing, and verify that the remote branch contains the commit after pushing. Avoid creating pull requests or task branches. If isolation requires a temporary branch or worktree, automatically integrate its changes into the original delivery branch, push that branch, and clean up the temporary branch or worktree. Never force-push or include unrelated changes. Report only genuine blockers such as conflicts, missing permissions, or failed validation.

After any non-trivial change, mention relevant edge cases and gotchas in the final response. State remaining work and the next useful step only when work genuinely remains.
