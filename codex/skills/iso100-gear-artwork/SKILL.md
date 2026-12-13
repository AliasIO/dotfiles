---
name: iso100-gear-artwork
description: Research, construct, refine, and validate clean model-specific SVG technical drawings for ISO100 camera and lens metadata cards. Use for daily gear draft manifests, explicitly approved promotions and accurate gear illustrations supported by exact-model dimensions and calibrated reference evidence; do not use for generic decorative icons or literal photo tracing.
---

# ISO100 Gear Artwork

Create restrained, recognisable technical drawings that could plausibly accompany manufacturer documentation. Preserve verified product geometry while removing photographic noise and nonessential surface detail. Reuse the catalog and deterministic tooling in `/Users/elbert/Projects/iso100`; do not duplicate them in this skill.

## Route the product

Read only the references needed for the current product, plus the shared QA reference:

- For camera bodies, read [references/cameras.md](references/cameras.md).
- For lenses, read [references/lenses.md](references/lenses.md).
- For smartphones, read [references/smartphones.md](references/smartphones.md).
- Before approving any drawing, read [references/qa.md](references/qa.md).

## Establish the evidence

Confirm the exact manufacturer, model, generation, mount, focal range, aperture and suffixes. Declare the depicted view and configuration, including extension state and removable accessories. Do not combine dimensions and imagery from different models or states.

Follow rules version 2 in `/Users/elbert/Projects/iso100/packages/portfolio-renderer/gear-artwork/README.md` (use the corresponding file in the task checkout). It is the durable evidence and calibration policy. Prefer manufacturer drawings, manuals, specifications and straight elevations, including attributable document mirrors. When incomplete, use clear exact-model reviewer, dealer or documented user references. Corroborate each defining feature supplied by a secondary source with a manufacturer source or independent exact-model reference; duplicate copies are one source. Prefer official dimensions. If unavailable, require two independent consistent published specifications with explicit model, mount, state and measurement conventions.

Combine complementary same-model views by assigning each retained feature to its sources. A kit image can establish the visible body silhouette and an identified body-only image can establish the mount. Record registration landmarks, scale, rotation and any justified correction. Three-quarter views corroborate state and ownership; they do not establish hidden orthographic contours. Near-straight views are usable only when residual perspective is bounded and no defining geometry remains unresolved. Never flatten perspective into a guessed elevation.

Record camera width, height and depth, or lens diameter and length, with their measurement conventions. Keep full silhouette bounds separate from published dimension datums: a flange-to-front lens length need not include the bayonet projection. Use `accuracy.calibration.bounds`, horizontal/vertical datum descriptions and references when the published ratio applies inside `renderBounds`. Extra projections still need measured source geometry. `sourcePixelBounds` remains the full calibrated extent used for source-to-SVG mechanical checks.

The 0.1% aspect-ratio check is an arithmetic constraint, not a claim about photographic precision. Keep precise numerical symmetry and straightness. Record source uncertainty separately in `accuracy.evidence`, with `rulesVersion: 2`, per-feature sources and identity notes, transforms, and deliberate omissions or bounded simplifications. A non-defining minor transition may be simplified only when its evidenced displacement is at most one stroke width at 160 × 100; record the bound and `recognitionCritical: false`. Uncertain identity, major proportions, silhouette landmarks, mount geometry or depicted state remain blocking. Do not invent them or hide them with a broad uncertainty allowance.

Download reference images only to a temporary directory; retain their page and image URLs in metadata but never commit or redistribute the images.

## Shared drawing contract

- Use a complete `0 0 160 100` SVG with `currentColor`, `fill="none"`, fully opaque strokes and no embedded raster images, scripts, external resources, text, transforms that conceal geometry, or style-driven overrides.
- Treat `1.6` as the normal stroke width. Use a documented narrower stroke only when the object's card-size weight requires it.
- Draw the verified outer silhouette first. Preserve product-specific proportions, intentional steps and corroborated asymmetry; discard pixel fluctuations, lighting edges, reflections and compression noise.
- Use deliberate straight segments, circular or elliptical geometry and restrained curves. A photograph is a measurement underlay, not the final path.
- Keep interiors sparse. Add only high-value boundaries or controls specified by the relevant product reference. Omit logos, labels, texture, ribbing, decorative seams, ticks and speculative detail.
- Represent each physical edge once. Avoid overlapping or translucent paths whose antialiasing creates darker strokes.
- Orient every lens with its camera mount on the left and front element on the right.

## Choose the operating mode

Use the active catalog only for an explicit product-artwork request or separately approved promotion. Add those products under `packages/portfolio-renderer/gear-artwork/catalog/{cameras|lenses}/{manufacturer}/{product-id}/`.

For scheduled work use the supplied date or the Australia/Melbourne calendar date. Read `docs/gear-artwork-demand.md`. If all claims are terminal and no ready candidates remain, stop without rewriting or committing. For the scheduled demand workflow, first run `npm run prepare:gear-artwork-drafts` and process only the claimed items in `packages/portfolio-renderer/gear-artwork/inbox/work/YYYY-MM-DD.json`. Work through group A and then group B; each group contains at most five items and the whole day contains at most ten. Ten is a maximum, not a quota. Put complete candidates under `gear-artwork/inbox/catalog/`, then resolve every claim with `npm run set:gear-artwork-draft-status` as either `draft-ready` or `blocked-evidence`. Use `blocked-evidence` when the permitted evidence cannot establish exact identity, compatible dimensions or a recognisable reconstruction; do not fill the quota with inferred or generic geometry. Include a structured `--block-code`, concise reason and useful reference URLs. New drafts must include current versioned evidence metadata. Never move scheduled drafts into the active catalog, deploy, or republish during that run.

Blocked claims can be reconsidered only through `npm run request:gear-artwork-retry` with a relevant rules-change or genuinely new evidence trigger; see `docs/gear-artwork-demand.md` for the supported codes and commands. Preserve earlier decisions. Queued retries share the next unclaimed day's ten-item limit. Never rewrite a finished day's manifest or requeue unchanged evidence. Identity/configuration ambiguity and embedded phone lens identities require new resolving evidence, not a relaxed view rule.

In either mode, store the complete source drawing in `candidates/<candidate-id>.svg` and the identity, exact aliases, depicted state, published dimensions and datums, references, candidate mapping, calibration and construction evidence in `metadata.json`. Follow `packages/portfolio-renderer/gear-artwork/schema/metadata.schema.json`.

Do not edit generated files under `gear-artwork/assets/`, `registry.json` or `approval.html` directly. Regenerate them from the catalog. Match exact normalized EXIF aliases followed by no artwork; never use a speculative product fallback.

Record enough construction evidence for another drafter to reproduce the result: source and render bounds, reference transforms, retained contour owners, deliberately excluded features, useful landmarks or axial stations, point counts, aspect-ratio error and silhouette overlap. Treat overlap as a gross diagnostic, not a design score.

## Approved promotion

Review-page markings alone do not authorize promotion. Resolve explicit approval to exact products and linked claims in the dated or on-demand manifest. Preserve blocked and unrelated claims. Use `npm run promote:gear-artwork-drafts -- --ids=...` for the approved IDs. Verify the promoted SVG and metadata against the reviewed sources, including any deliberate exact-alias merge with an identical SVG. Regenerate and check both active and draft outputs, then inspect the actual cards. Skip dated previews when no drafts remain.

## Generate and validate

For active-catalog work, run:

```sh
npm run generate:gear-artwork
npm run check:gear-artwork
npm run test:gear-artwork
npm run build
git diff --check
```

For scheduled drafts, run:

```sh
npm run generate:gear-artwork-drafts
npm run check:gear-artwork-drafts
npm run preview:gear-artwork-drafts -- --work-date YYYY-MM-DD
npm run test:gear-artwork
npm run build
git diff --check
```

For active-catalog work, render only the products under review:

```sh
npm run preview:gear-artwork -- \
  --ids=<product-id>[,<product-id>...] \
  --output=/tmp/iso100-gear-preview.png
```

Inspect the exact-size, enlarged and light/dark results according to [references/qa.md](references/qa.md). Follow repository instructions for committing and pushing implementation work. Artwork generation never authorizes a deployment, portfolio republish or customer-portfolio change.
