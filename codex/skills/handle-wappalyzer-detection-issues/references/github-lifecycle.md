# GitHub Lifecycle

In `pr-only` mode use only the repository, branch, commit and PR sections. Reference the issue without automatic closing keywords and stop after verifying the PR. The complete lifecycle applies only to `publish-one` or `backlog`. Those modes require an explicit user request for GitHub publication or backlog processing.

## Codex identity for wappalyzer/wappalyzer

Use only the following helper for automated publication, including updates to existing work. Run from the task checkout. Stop on failure without falling back to personal credentials, SSH, plain gh or a connector. Verify remote results before retrying an interrupted operation. The helper requests a short-lived, single-repository installation token using the wappalyzer AWS profile and revokes it after use. Never print credentials.

```sh
bot="$HOME/Projects/dotfiles/codex/skills/handle-wappalyzer-detection-issues/scripts/bot.mjs"
node "$bot" check
# After validation and staging only the intended files
node "$bot" commit "$subject"
node "$bot" push "$branch"
node "$bot" pr "$branch" "$subject" "$pr_body_file"
# Only for an explicitly requested new issue
node "$bot" issue "$title" "$issue_body_file"
# Only for authorized issue handling
node "$bot" comment "$number" "$comment_file"
node "$bot" label "$number" "$label"
node "$bot" close "$number"

# Only when merging this task's PRs is explicitly authorized. Use the SHA recorded at publication.
node "$bot" merge "$pr_number" "$published_head_sha" --apply
```

For an explicitly authorized extension release, the release helper calls `push-release vX.Y.Z <commit-sha>` to atomically publish the verified release commit to `master` and create its matching tag. It then calls `publish-release vX.Y.Z <commit-sha> <changelog-file>` to verify the remote tag and create or verify the published GitHub Release. Use comment for PR conversations too. The helper appends the Codex signature when absent. Confirm issues, PRs and comments show wappalyzer-contributions[bot] and the signature. The issue command requests only issue-write permission and verifies the open issue by reading it back. For catalog leads, use the guarded publisher in [discovery.md](./discovery.md) to run the final checks and invoke this command. For unsupported writes, stop and report the missing operation.

When the task explicitly authorizes automatic merges, record its PR number and validated, bot-published head SHA as soon as the PR opens. Complete the normal issue lifecycle, wait for the PR's Validate workflow and other checks, then merge through the helper. It uses `gh` for read-only check and review queries and the bot installation for the merge. Omit `--apply` for a read-only readiness check. GitHub receives the expected head SHA and enforces its branch rules. Record the confirmed merge SHA. Reconcile interrupted attempts against GitHub and carry blocked PRs forward with their recorded heads.

## Repository and branch

- Use the same GitHub repository for the issue, branch publication, PR, labels, comments, and closure.
- Work in `$HOME/Projects/wappalyzer/extension` for definition changes.
- Do not assume its current `origin` is the issue repository. Inspect remotes and add or use the correct remote when necessary.
- Start from a clean, current target default branch; in this workspace it is normally `master`.
- Create a fresh `<tool>/...` branch (such as `codex/...`, `claude/...`, or `antigravity/...`) for each accepted issue.
- Never combine accepted issues. Use one issue, branch, commit, and PR, even when changes are adjacent or touch the same JSON file.
- In backlog mode, finish the PR, label, comment, and closure for the current issue before starting another.

## Commit and PR

Use the same concise subject for the commit and PR title:

- `add <technology name>` for a new definition
- `update <technology name>` for detection, icon, or metadata changes

Keep the individual review file required by `add-wappalyzer-technology` with its definition change. When updating an older PR, transfer only its affected records using the current review writer. If both sides reviewed the same technology, reconcile sources, dates, dictionary evidence and open questions against the final definition before updating its hash. Leave unrelated reviews intact.

Validate with `yarn validate` in `$HOME/Projects/wappalyzer/extension` before committing.

The PR body must include:

- a concise summary
- the example websites used as evidence
- validation performed
- a reference to the original issue
- the fingerprint and metadata rationale
- meaningful issue-stub suggestions that were rejected or omitted, with reasons

End every PR body, PR comment, and issue comment with this exact final line matching the tool running the task (`— Codex`, `— Claude`, or `— Antigravity`):

```text
— <Tool>
```

Prefer `--body-file` or a safely quoted here-document over inline shell strings. Keep the main resolution note concise and project-facing; put any reporter-facing explanation in a `Customer note:` section (see below).

## Junk submissions

In `publish-one` or `backlog` mode, close an issue classified as `JUNK` with `node "$bot" close "$number"` after the bot access check. Close directly without posting a comment or changing any labels. Verify the closed state and bot attribution. Group repeated junk submissions in the backlog summary.

## Detection labels and closure

Query the target repository's live labels before editing the issue. Never use `Acknowledged`.

Every handled in-scope issue is commented on, given the most accurate label, and closed. Apply the comment and label before closing.

| Label | Use when | Required resolution note |
| --- | --- | --- |
| `Accepted` | A new PR was opened in this run | Link the PR, explain that it tracks the change, and state that the intake issue is being closed in favor of the PR |
| `Already added` | The requested definition or fix already exists and needs no PR | Point to the existing definition or completed work |
| `Fixed` | A concrete fix is already merged into the default branch or shipped | Link or identify the merged fix; never use this for unmerged work |
| `Works as intended` | Current behavior is correct or the report is not reproducible | State the verification result |
| `Won't fix` | The behavior is understood but intentionally unsupported or cannot be implemented safely | State the reason |
| `Not eligible` | Normal extension intake fails the support or eligibility bar | State the eligibility reason |
| `More info needed` | Investigation still has a concrete blocker | State exactly what information or usable evidence is missing, why it is required, and include a `Customer note:` asking the reporter to reply with those details |

### Customer note

When closing a form-submitted issue, the contributor email webhook extracts an optional `Customer note:` section from the closing maintainer comment (stopping before the leading `—` signature line) and includes it in the customer's email:

```text
Customer note:
Please reply with two or three live public websites using Example Tool and any visible client-side signal (such as a script URL, cookie, or HTML attribute).
```

- **Required** when closing as `More info needed`: state clearly what specific information or live URLs are missing so the customer can reply directly to the email.
- **Recommended** when closing as `Not eligible`, `Won't fix`, or `Works as intended` (or whenever a brief plain-English explanation helps the customer understand the decision).
- Write plain, helpful text with no internal jargon, no private GitHub/PR links, and no signature; keep the tool signature (`— Codex`, `— Claude`, or `— Antigravity`) as the final line after the note.
- Post the comment and apply the label **before** closing the issue so the `closed` webhook captures both the final label and the customer note.

Leave `NOT_THIS_SKILL` issues open and untouched.

For `Accepted`, do not rely on automatic PR closure. After the PR exists, post the PR link and closing explanation, apply `Accepted`, and close the issue manually. For every other in-scope resolution, post the required note, apply the label, and close manually.

## Completion report

Make every issue and PR reference clickable. Report each detection issue's classification, resolution label, PR when present, and closure result. Report junk closures separately from issues left open for human triage.
