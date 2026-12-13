# Shared artwork QA

Perform these checks after the product-specific reconstruction is complete.

## Geometry

- Confirm the aspect ratio between the declared dimension datums differs from the published ratio by no more than `0.1%`. Audit the full silhouette separately; never force flange length to include a bayonet projection. This checks calibration arithmetic, not source measurement precision.
- Compare the unlabeled drawing with the correctly transformed, identified source evidence. The depicted state, mount or front orientation and defining proportions must be immediately legible.
- Treat silhouette overlap as a diagnostic for scale, orientation and gross contour errors. Compare against a cleaned evidence mask and never optimize paths to photographic pixels.
- Inspect enlarged contours for unsupported kinks, waves, inflections, flat spots and asymmetry. Every retained irregularity needs a physical owner and adequate evidence.
- Audit every span classified as mechanically straight in source coordinates. Horizontal spans must share one exact `y`, vertical spans one exact `x`, and oblique spans must be mathematically collinear within SVG serialization precision. Reject a nearly straight Bezier or multi-segment drift even when its deviation is less than one stroke width.
- Compare each recognition-critical crest, valley, step and shoulder against the calibrated reference. Reject simplification that increases its displacement, separates an overlapping assembly into a cartoon-like lobe or converts a shallow roofline transition into an emblematic hump.
- For layered camera rooflines, audit the chassis deck, centered housing and control or dial envelopes as separate station groups before judging the composed silhouette.
- For every nominally bilateral subassembly, verify that paired construction stations are exact reflections about its declared centerline. Audit the subassembly independently; do not mirror verified asymmetry elsewhere on the product.
- Verify that each bilateral centerline maps from a recorded source coordinate or drawing datum rather than from the finished draft. Audit the complete owned subassembly through its chassis junction, not only its highest plateau.
- For a rotationally symmetric lens, verify exact top/bottom symmetry only after removable accessories, one-sided controls and photographic noise have been excluded from the technical profile.
- Validate every declared mechanical check numerically: reflected station pairs, terminal station ownership, platform and cluster centres, and painted clearances must agree with the SVG construction evidence.

## Evidence uncertainty

Verify source identity, state and per-feature provenance before accepting geometry. Secondary-source defining features need manufacturer or independent exact-model corroboration. Check each declared transform against measured registration landmarks. A missing official elevation alone is not a blocker when the permitted evidence supports reconstruction.

For each uncertainty, check whether the feature is omitted or a supported non-defining simplification. A simplified feature must have an evidenced maximum displacement no greater than one declared stroke width at card size. This allowance does not relax exact arithmetic, stroke clearance or straightness. Block unresolved defining geometry, incompatible dimensions and ambiguous identities. Review pages must disclose sources, datums and uncertainty; inspect the evidence as well as the rendered result.

## Stroke rendering

- Rasterize at exactly `160 × 100`, then inspect a nearest-neighbour enlargement as well as the complete light and dark cards.
- Use fully opaque `currentColor` strokes. Reject opacity, duplicate contours and overlaps that make intersections appear darker.
- Evaluate visible clearance between painted edges: `centerline gap - (stroke width A + stroke width B) / 2`. Keep at least one larger-stroke-width of visible clearance between separate features; use more for recognition-critical gaps.
- For smartphones, apply that clearance check both inside the camera platform and between the platform contour and the device contour. Any card-size inset adjustment must translate the platform and every owned feature together.
- Rasterize the exterior path as a filled silhouette, erode it by one normal stroke width and verify that every interior control is fully contained in the remaining mask. Reject a floating, crossing or contour-hugging control unless its documented physical ownership makes it part of the exterior silhouette.
- Inspect every intended T-junction. A divider that owns the silhouette must meet it exactly without a gap, extension or dark nub. Prefer a compound path with shared coordinates.
- Inspect every divider adjacent to an exterior step at exact size. Reject a narrow bright slit, merged black wedge or corner heavier than the normal stroke. If the divider and step are one physical transition, replace the near-parallel lines with one shoulder-aligned interior bridge; if they are distinct but cannot preserve clearance, omit the less important line.
- Inspect inner and outer painted corners. Choose local line joins and radii so square apertures remain square and rounded enclosures remain rounded on both painted edges.
- Inspect the far-left and far-right endpoints separately for disconnected lines, unsupported staircase steps and noisy terminal geometry.
- Include enlarged diagnostic crops for each applicable high-risk region: camera roofline and hot shoe with centreline, both lens terminal zones, and smartphone camera platform with centre guides. These crops supplement rather than replace the exact-size and complete-card review.

## Acceptance

Reject a drawing that is dimensionally valid but reads as a generic product family, the wrong model, or the wrong depicted state. Also reject a drawing that is photographically close but visibly noisy, wavy or inconsistently drafted.

Approve only after source SVG validation, generated-output checks, exact-size inspection, enlarged inspection and light/dark card review all pass.
