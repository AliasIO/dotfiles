---
name: add-wappalyzer-technology
description: Research, validate, add, or update Wappalyzer browser-extension technology definitions and icons in `extension/`. Use for technology eligibility, live-site evidence, false-positive analysis, fingerprints, metadata, categories, CPEs, pricing, icons, and local behavioral validation. An inspection request is read-only; “add”, “fix”, or “update” permits implementation followed by a task-scoped commit and direct upstream push under the global delivery rule, while PRs, issue mutation, releases, and deployments use their explicit workflows.
---

# Add Wappalyzer Technology

## Authority

- Select Inspect for research, review, or diagnosis and do not edit files.
- Select Implement only when the user asks to add, fix, or update a definition. Limit work to task-owned files and validation.
- After validation, commit and push task-owned changes directly to the current upstream branch under the global delivery rule. Do not open a PR, mutate an issue, release, or deploy through this skill; when another explicitly requested workflow owns publication or issue lifecycle, follow that workflow instead.

## Load the right guidance

- Read the root and `extension/` scoped project `AGENTS.md` files before working. They own repository, consumer, schema, and runtime invariants.
- Read [repository.md](references/repository.md) for canonical paths, capture helpers, and validation.
- Read [eligibility.md](references/eligibility.md) before spending time on evidence.
- Read [detection-research.md](references/detection-research.md) for browser evidence and fingerprint design.
- Read [metadata-and-icons.md](references/metadata-and-icons.md) when metadata, pricing, categories, CPE, or an icon is in scope.

## Workflow

1. Confirm the product identity, canonical website, likely category, and requested outcome. Apply the eligibility gate; stop early with a reason if the candidate is out of scope.
2. Inspect the existing definition, related technologies, schema, README, validator, and relevant Git history in `extension/`.
3. Gather at least two independent positive implementations and one unrelated control. Target three to five positives and one or two controls when practical; cover materially different integration modes such as vendor-hosted and custom-domain deployments. For a vendor-owned asset or delivery-host signal, also include an attribution control that references such an asset without initializing the vendor's software; an unrelated negative alone is insufficient.
4. Capture each site in a real browser with a short post-load observation window. Raw HTTP evidence may support the analysis but cannot replace browser evidence for a detection change.
5. Compare captures, separate first-party host signals from third-party product signals, and select the narrowest repeatable evidence. Prefer complementary rules and a realistic path to confidence `100`.
6. In Implement mode, edit the canonical definition/icon files in `extension/`. Omit uncertain metadata rather than guessing.
7. Rerun the edited definition on every live positive and control, then run the existing `yarn validate` suite. For routine technology additions, including those with version detection, use these checks without adding technology-specific tests or fixtures.
8. Report evidence, chosen fingerprints, controls, omissions, and uncertainty. If browser capture is unavailable or evidence remains ambiguous, stop without shipping a weak rule.

## Evidence baseline

- Apply the extension scoped first-party/third-party detection boundary before accepting any signal.
- Prefer product-specific JS globals, request hosts/XHR, script URLs/content, DOM, metadata, and headers. Use cookies cautiously and scope plugins/themes with dependency fields.
- Treat delivery and integration as separate evidence. A vendor-hosted asset does not by itself prove the consuming page uses the vendor's player, SDK, analytics, CMS, or framework. Use asset-host rules only when the definition intentionally identifies the delivery or hosting service.
- Verify client versions as recognizable shipped software versions; do not expose API, schema, protocol, wrapper, or snippet versions as the technology version.
- Avoid generic globals, hosts, CDN markers, marketing links, and rules that match dynamic user/bootstrap text.
- For a browser-undetectable backend technology, prefer a safe `implies` relationship from an existing detectable technology over a weak standalone rule.

## Catalog applicability reviews

- When adding a technology, assess both CPE and version applicability and record source-backed decisions under `extension/reviews/`. Follow `extension/reviews/README.md` and `extension/docs/cpe-audit.md` for the record format and queue commands.
- Store one complete object per technology. From the extension root use `node bin/catalog-reviews.js --path NAME` to locate it and `node bin/catalog-reviews.js --write FILE` to save it. Batch writers should use the exported `readReviews` and `writeReview` helpers. Stage only affected review paths. Keep generated queues and summaries outside Git.
- When changing relevant identity, metadata or detection rules, reassess the existing record and update its definition hash only after checking the affected conclusions. Preserve original evidence dates for reused research.
- Use the existing CPE dictionary audit for mapping proposals. Review-only work assesses existing version support without adding detection behavior.
- For every new or modified technology, check publisher release semantics and record the outcome under `version.research` as described in the register README. Reopen research when definitions or publisher signals change, a capture proves unreliable or an engine limitation is resolved. Record missing evidence and revisit conditions.
- For version changes, compare identical public observations before and after through the indexed resolver and applicable browser and CLI paths. Use two independent positives per method, an unrelated control and multiple releases where available. Check missing, misleading and conflicting values. When correcting an existing version rule, cover the regression with a focused test. Preserve product identification. Mark limited distribution support explicitly and leave unknown installed releases unlabelled.
- Run the review tests and `yarn validate`. Refresh external version reports with `bin/version-reviews.js` for cohort work. Keep raw observations outside Git.
- During manual quarterly dictionary reconciliation, revisit changed mappings and unresolved cases whose recorded conditions are met. This does not authorize creating a schedule.

## Delivery

After an upstream implementation push, follow both dependency paths in the Wappalyzer project instructions. Verify legacy consumers and the automatic v5 source update independently. Runtime deployment and browser store release need separate authority.

- Name the positive and control sites used.
- State which browser-observed fields support each rule and why they are specific.
- State whether all positives and controls were retested after the edit.
- List intentionally omitted fields such as `cpe`, `pricing`, or `icon` and explain uncertainty briefly.
