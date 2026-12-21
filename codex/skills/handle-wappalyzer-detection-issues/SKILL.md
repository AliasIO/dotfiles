---
name: handle-wappalyzer-detection-issues
description: "Discover public catalog leads or inspect, implement, publish, or batch-process GitHub issues about missing, broken, false-positive, or metadata-only Wappalyzer extension detections. Use for a specific issue URL or number, or when explicitly asked to action the detection backlog. Select the least-authorized mode: inspect only reads and classifies; implement makes, validates, commits, and directly pushes an extension change under the global delivery rule without mutating the issue; pr-only opens the requested PR without mutating the issue; publish-one handles an explicitly requested issue lifecycle including labels, comments and closure; backlog repeats publish-one oldest-first only when the user explicitly requests a batch. Discovery queues leads privately and files screened issues only with explicit authorization. Delegate technology-definition research to add-wappalyzer-technology."
---

# Handle Wappalyzer Detection Issues

Handle GitHub intake around browser-extension technology definitions without duplicating the detection-authoring rules owned by `add-wappalyzer-technology`.

For Codex automated writes to `wappalyzer/wappalyzer`, always use the bot helper in [github-lifecycle.md](./references/github-lifecycle.md), including commits and pushes. Never fall back to a personal account. Keep the final `— Codex` signature.

## Select a mode

Choose the least-authorized mode supported by the user's request:

| Mode | Trigger | Allowed effects |
| --- | --- | --- |
| `inspect` | Review, summarize, classify, or choose an issue | Read GitHub and local files only |
| `discover` | Check public technology catalogs or backfill missing detection leads | Use [discovery.md](./references/discovery.md). Scan privately. Create issues only when authorized. |
| `implement` | Fix or implement a specific issue | Edit and validate files in `extension/`, then commit and push task-owned changes directly upstream under the global delivery rule; do not open a PR or mutate the issue |
| `pr-only` | Explicitly open a PR for an issue | Implement on an isolated branch, validate, push the branch and open the PR. No issue mutations. |
| `publish-one` | Explicitly action or publish a specific issue | Apply the issue's resolution from the GitHub lifecycle. Open a PR for an accepted change. |
| `backlog` | Explicitly process or action multiple backlog issues | Repeat `publish-one` oldest-first, completing each issue before starting the next |

An issue URL alone authorizes `inspect`. Default to one issue unless the user explicitly requests a batch or count. If the request is ambiguous, stay in the less-authorized mode and report what remains.

## Required references

- Read [intake.md](./references/intake.md) before classifying an issue.
- Read [github-lifecycle.md](./references/github-lifecycle.md) completely before any `pr-only`, `publish-one` or `backlog` action.
- Load and follow `add-wappalyzer-technology` before researching or editing a definition. That skill owns eligibility, live-site evidence, fingerprints, metadata, icons, and detection validation.

## Workflow

For `discover`, follow [discovery.md](./references/discovery.md) and stop after the requested scan or issue creation. Follow the intake steps below for existing issues.

1. Resolve the issue repository from the URL or explicit user instruction. For backlog polling without another explicit repo, use `wappalyzer/wappalyzer`; do not substitute `AliasIO/wappalyzer`.
2. Fetch the full issue body and every comment. Prefer authenticated `gh`; use the bundled helper when a normalized payload or token fallback is useful.
3. Apply [intake.md](./references/intake.md) and classify the issue as `ADD`, `FIX`, `META`, `JUNK`, or `NOT_THIS_SKILL`.
4. Stop after reporting the classification in `inspect` mode.
5. For `ADD`, `FIX`, or `META` in an implementation-capable mode, work in `$HOME/Projects/wappalyzer/extension`, load `add-wappalyzer-technology`, and validate the result with `yarn validate` there.
6. In `implement` mode, commit and push validated task-owned changes directly to the current upstream under the global delivery rule, complete required dependency propagation, and verify that the remote contains the commit. Do not open a PR or mutate the issue in this mode.
7. In `pr-only` mode follow only the repository and PR steps. Leave the issue open and unchanged. In `publish-one` or `backlog`, follow [github-lifecycle.md](./references/github-lifecycle.md) for detection resolutions and junk closures. Keep one accepted issue per branch, commit, and PR.
8. Report every referenced issue and PR as a clickable Markdown link.

## Fetch helper

Fetch one issue with comments:

```bash
node "$HOME/Projects/dotfiles/codex/skills/handle-wappalyzer-detection-issues/scripts/fetch_issues.mjs" \
  --url https://github.com/wappalyzer/wappalyzer/issues/12345 \
  --comments \
  --pretty
```

List a narrow oldest-first candidate set with `gh`:

```bash
gh issue list \
  --repo wappalyzer/wappalyzer \
  --state open \
  --limit 20 \
  --search 'sort:created-asc' \
  --json number,title,createdAt,labels,url
```

## Delivery

State the selected mode and classification, what evidence or validation was used, and which local or remote actions were performed. Call out missing GitHub access before promising publish actions.
