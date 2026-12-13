# Camera body reconstruction

Use this workflow for a front-elevation camera body. The target is a detailed, calibrated exterior contour with a deliberately sparse interior—not a generic camera icon and not an unedited photograph trace.

## Evidence hierarchy

1. Manufacturer technical drawing or vector line art.
2. High-resolution, straight-on manufacturer cutout with transparent or plain background.
3. Corroborated exact-model reviewer, dealer or documented user elevations under the shared evidence policy.
4. Complementary front, top, side or three-quarter views to classify occlusion and corroborate features; record which source supports each feature.

Do not infer the front contour from a three-quarter image. If a control obscures the underlying body outline, either retain that control as part of the visible exterior silhouette or bridge the obscured span with the simplest contour supported by another adequate exact-model view. Never invent a hidden crest, valley or grip boundary.

## Clean evidence contour

Calibrate the source to the published width-to-height datums (separate them from full bounds when their measurement convention excludes projections), then create a cleaned exterior mask before vector drafting. Classify every apparent protrusion, notch or asymmetry:

- Retain geometry shown in a manufacturer technical drawing.
- Retain a photographic feature when it is clear in the primary high-resolution elevation and corroborated by a manufacturer or independent exact-model view.
- Omit a fluctuation found only in a low-quality edge, shadow, reflection or compressed alpha boundary.
- Omit a feature whose final displacement is smaller than roughly two stroke widths unless it is unmistakably model-defining.
- Preserve corroborated camera asymmetry. Do not mirror or average the two sides merely for neatness.

Use the cleaned mask—not the raw alpha mask—as the comparison target.

## Outer contour

Preserve enough exterior landmarks to retain the model's real grip shoulder, top deck, viewfinder or prism housing, side walls, base profile and intentional mechanical steps. A typical detailed camera contour may need roughly 25–50 deliberate anchors; this is a useful scale, not a quota.

Fit the contour with mechanically appropriate lines and restrained curves:

- Preserve measured bounds and the position of recognition-critical transitions.
- Use straight runs for visibly straight chassis edges.
- Classify every long chassis edge as straight, curved or transitional before drafting. Encode a mechanically straight span as one exact horizontal, vertical or mathematically collinear segment; do not preserve sub-stroke photographic drift with near-straight Beziers or accumulated endpoint changes. Confine curvature to the measured corner or moulded transition, and join it tangentially to the declared straight run at an explicit station. Do not apply this rule to a verified bow, taper, grip flare or base step.
- Use one or two tangent-continuous curves for a moulded shoulder rather than a generic broad arc or a chain of waves.
- Retain verified small roofline steps that distinguish adjacent housings or controls, but eliminate pixel-scale staircases.
- Every kink, extremum and inflection must correspond to a visible physical feature.
- Do not improve neatness by erasing confirmed asymmetry or by replacing a detailed contour with a generic capsule-like envelope.

Simplification must reduce noise without amplifying form. Compare the cleaned path against the calibrated reference as signed contour displacement: a retained crest, valley, step or shoulder must not project farther from the underlying chassis than the evidence supports merely to improve recognition. Reject silhouettes that turn shallow mechanical transitions into isolated lobes, bells, ears or other emblematic shapes. When a roofline contains several overlapping subassemblies, construct and record the main chassis deck, centered housing, control or dial envelope and their junctions as separate measured station groups before composing one exterior path. Preserve their relative height, width, slope and overlap; do not replace the group with a sequence of generic rounded humps.

Treat nominally bilateral subassemblies separately from the asymmetric camera body. For a viewfinder or prism housing, hot shoe, centered flash housing or similar assembly, establish its physical centerline from an orthographic reference and record it as a construction landmark. Define paired left/right stations as equal offsets from that centerline instead of independently eyeballing both sides. When the evidence shows that the shoe and housing share a centerline, mirror their corresponding steps, slopes and curve endpoints exactly; retain a documented offset when the product is genuinely asymmetric. This local symmetry rule never authorizes mirroring the grip, control shoulders or complete body.

Construct each such subassembly from its centerline and one measured half-profile, then reflect that half numerically. Record the centerline and paired stations in the applicable mechanical checks. Do not place the SVG path's start/end seam inside the hot shoe or another bilateral roofline subassembly: a close-path seam can silently remove a step from one side. Start the composed exterior path on an unambiguous chassis run, or write both sides of the subassembly explicitly before continuing into the asymmetric body.

Calibrate the centerline itself from the source drawing or image. Record the source coordinate or drawing datum, its physical basis and the transform into the shared view box; never derive the axis from the draft's existing points or from an approximate visual midpoint. Use the lens-mount, sensor, optical or published chassis axis only when the reference establishes that the subassembly shares it. A perfectly mirrored feature around the wrong axis still fails.

Define a bilateral subassembly's scope by physical ownership, not by the smallest obvious rectangle. A hot-shoe check must include its base ledges and every centered viewfinder or prism-housing slope down to the documented junction with the asymmetric chassis when those parts form one visible roof assembly. Record and mirror the complete half-profile station sequence. Do not validate only the top plateau while leaving its supporting ledges, clearance or shoulders guessed or asymmetric.

Inspect the far left, far right and complete roofline separately. The result should resemble vendor technical line art when the interior details are hidden.

Before acceptance, render an enlarged roofline crop with the recorded centerline overlaid. Reject the drawing when a nominal pair differs in x offset, y coordinate, slope endpoint or step topology, even when the complete body intentionally remains asymmetric.

## Interior default

For an interchangeable-lens camera body, keep only:

- the exterior lens-mount boundaries needed to establish its diameter and structure;
- the sensor aperture, using its physical aspect ratio and square mechanical corners where appropriate; and
- the shutter button when it remains clear at card size.

Omit the internal handgrip boundary by default. Add it only when a manufacturer technical drawing or multiple unambiguous orthographic views establish a clean physical boundary and it materially improves recognition. Omit other buttons, lamps, labels, mount fasteners, logos, seams and textured material changes unless explicitly requested.

Treat the outer contour as the containment boundary for interior features. Unless metadata explicitly classifies a control as part of the exterior silhouette, its complete painted stroke must remain inside the body with at least one normal stroke width of visible clearance from the painted contour. Check this against a filled silhouette eroded by the required clearance, not by eye alone. If a shutter button or other optional control cannot fit at card size without crossing or crowding the contour, omit it rather than move it to an inaccurate position. Maintain the same clearance between the mount and sensor. Use a compound path for a structural line that genuinely meets the outer contour so the joint is painted once.

## Provenance

Record:

- the primary elevation, physical dimensions and source bounds;
- every supporting view and its identity evidence used for corroboration;
- the cleaned-contour method and retained landmark count;
- confirmed asymmetric features and rejected photographic artefacts;
- deliberately omitted interior features; and
- diagnostic overlap against the cleaned evidence mask.

Passing the global ratio or overlap checks does not excuse a wrong local contour. Conversely, do not distort a clean technical path merely to match photographic antialiasing.
