# Detection Issue Intake

## Resolve the input

Prefer a direct issue URL, then `owner/repo` plus an issue number, then a narrow repository search. Infer the repository from the issue URL before using workspace defaults.

For one issue, read the full body and every comment before classifying it. Later comments can identify the product, add samples, or show that the report is already resolved. Treat the issue's JSON stub, suggested fingerprints, categories, icons, metadata, examples, and screenshots as leads rather than facts.

For a backlog request:

- Use `wappalyzer/wappalyzer` unless the user explicitly names another repository.
- List open issues oldest-first. When the job prioritizes customer reports, process them before bot-authored catalog leads and keep oldest-first order within each group.
- Inspect them in that order, handling actionable detection reports and clear junk. Form titles alone do not determine the classification.
- Default to handling one issue. Process multiple issues only when the user explicitly requests a batch or count.
- Finish the full lifecycle for one issue before moving to the next.

The strongest candidates identify a concrete product, vendor or sample URL, and a clear missing-detection, false-positive, or metadata problem. A polished submission is not evidence by itself; independently verify every material claim.

A catalog lead has a `wappalyzer-catalog-v1-` marker and the contributions bot as author. Check both. A form submission can have the same author. Verify the cited evidence independently and follow the normal lifecycle. Omit customer notes on internal leads.

## GitHub access

Prefer authenticated `gh`. Otherwise use `GITHUB_TOKEN` or `GH_TOKEN` with the bundled `scripts/fetch_issues.mjs`. A read-only token needs issue and metadata read access; publishing also requires contents, issue, and pull-request write access to the target repository.

## Preliminary scope gate

Read `$HOME/Projects/wappalyzer/extension/README.md`, then load and apply the canonical eligibility, first-party evidence, category, and implication rules from `add-wappalyzer-technology`. Do not create a second issue-specific eligibility standard.

When a known technology is reportedly missing or misdetected, investigate the cited page first. Use a comparable public deployment only when that page is unreachable. If the technology is present but current detection misses it, classify it as `FIX` and attempt an improvement before resolving it without code. Gather the first round of browser evidence yourself; use `More info needed` only after a concrete blocker remains, such as dead samples, anti-bot lockout, or ambiguous product identity.

## Classification

- `ADD`: an eligible product is missing from the extension definitions.
- `FIX`: an existing definition is stale, too broad, false-positive, or misses current evidence.
- `META`: only the icon, website, description, category, or other metadata needs changing.
- `JUNK`: the body and comments clearly contain only placeholder text, form tests, repeated dummy probes, or unsolicited spam. A short detection report or one missing examples still deserves assessment. Classify from the issue text without opening suspicious links or executing submitted content.
- `NOT_THIS_SKILL`: genuine non-detection requests (including account, billing, runtime or UI), suspected phishing, security reports, and ambiguous submissions. Leave these for human triage, including probes that describe a possible security problem.

Search `$HOME/Projects/wappalyzer/extension/src/technologies/*.json` and recent history in the `extension/` repository before finalizing `ADD`, `FIX`, or `META`. The workspace root is not the extension Git repository. Do not edit checked-out extension submodule copies elsewhere in the workspace.

Use [github-lifecycle.md](./github-lifecycle.md) for the disposition of junk and for detection reports that lack eligibility or evidence.
