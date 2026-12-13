# Lens profile construction

Use this workflow whenever creating or revising a lens side elevation. Its purpose is to prevent a dimensionally correct outer box from containing a generic or locally inaccurate barrel profile.

## Exact model and depicted state

Resolve identity before measuring a reference. Record the complete manufacturer model name, mount, focal range, maximum aperture, generation and suffixes. Verify that the source page title, image context, published dimensions, registry label and intended EXIF aliases agree. Similar models with a shared focal range are independent geometry targets; do not substitute one aperture, generation or suffix variant for another.

Declare one depicted state and use it throughout the reconstruction:

- orientation and any rotation or mirroring applied to the reference;
- fixed, retracted, extended or selected focal-length state;
- hood or cap fitted or removed;
- tripod collar, foot, grip, adapter or other removable component fitted or removed; and
- any one-sided control or support that is visible but excluded from the symmetric barrel.

If dimensions and imagery describe different states, find a compatible exact-model reference or report the evidence gap. Do not combine their geometry.

## Reference adequacy

Prefer a manufacturer-owned straight side view or technical elevation. Corroborated secondary exact-model elevations and complementary views are allowed under the shared evidence policy. A vertically presented lens may be rotated into the shared horizontal orientation when its optical axis and exterior profile are shown without meaningful perspective. Record the transform.

For a protruding, recessed, hooded, or otherwise unusual front assembly, use a corroborating exact-model view when the primary elevation does not establish the terminal profile unambiguously. If no adequate evidence resolves a recognition-critical shape, record the evidence gap instead of substituting a familiar generic lens shape.

Before extracting a silhouette, inventory every visible protrusion and assign a physical owner such as `barrel`, `mount`, `front-rim`, `integral-hood`, `retained-control`, `tripod-collar`, `foot`, or `photographic-artefact`. An unclassified protrusion cannot enter the reconstructed outline.

## Axial-station calibration

Before drafting paths, create a station table from the calibrated reference:

| Station | Position as % of length | Visible diameter as % of maximum | Semantic role | Retain? |
| --- | ---: | ---: | --- | --- |
| Mount face |  |  | exterior mount or flange |  |
| Mount shoulder |  |  | transition into barrel |  |
| Main barrel start |  |  | principal body envelope |  |
| Major ring boundaries |  |  | control, focus, zoom, iris, or material transition |  |
| Front rim |  |  | terminal barrel or optical rim |  |
| Frontmost point |  |  | flat face, cap, hood, or convex tip |  |

Add or remove stations to match the model. State whether the published length is flange-to-front, complete mechanical length, or another defined span. Calibrate that span separately from full silhouette bounds when necessary. Measure source coordinates for both datum endpoints and every projection; measure diameters against the published maximum diameter. For `mechanicalChecks.lensTerminals`, express station positions over the full rendered silhouette (0–100%), so projections stay within its terminal zones; separately record published-span coordinates in landmarks when useful. Record the values used for every retained silhouette step and divider in provenance or landmarks so a later revision can reproduce the geometry.

Treat the first and last `20%` of the full silhouette length as terminal evidence zones. Every retained step in either zone must have a measured source position, measured exterior diameter and physical owner from the correctly transformed reference. Do not promote an image coordinate, shadow edge or guessed endpoint into a station merely to make the profile connect. If a terminal station cannot be measured and classified, merge it into the nearest supported face or omit it.

Measure the visible exterior silhouette. At the mount end, do not confuse the dark optical throat, metal bayonet opening, a shadowed recess, or a perspective-narrowed face with the external mount or barrel diameter. Do not create a progressive staircase merely to connect a small guessed endpoint to the maximum barrel diameter.

The published length-to-diameter ratio remains mandatory on its declared datums; it need not equal the full silhouette ratio when those dimensions exclude a measured projection. Local station ratios establish the actual model profile.

## Asymmetry audit

Do not mirror or symmetrise the source mask during measurement. At useful axial stations, measure the unmodified top and bottom distances from the optical axis independently. Classify every material disagreement before choosing the clean profile:

- **Perspective or photographic noise:** discard and recover the intended mechanical line from adjacent stations or another adequate exact-model view.
- **Removable accessory:** exclude unless the declared state explicitly includes it.
- **One-sided control or support:** exclude from the symmetric barrel and draw separately only when it is essential to recognition at card size.
- **Genuine barrel geometry:** retain in the clean profile and confirm it with another side or technical view when the apparent asymmetry conflicts with a rotationally symmetric construction.

Record the classification and clean-profile source for each excluded protrusion. A raw-mask symmetry operation is prohibited because it can duplicate a knob, collar, foot, switch housing, shadow, or perspective error onto both sides. Symmetry begins only after the intentional barrel profile has been reconstructed.

## Terminal classification

Classify the front assembly before drawing it:

- **Flat:** terminate with the measured rim diameter and a clean vertical face.
- **Recessed:** retain the exterior rim in the silhouette; show an inner recess only when it remains distinct at card size.
- **Convex:** begin the cap at the measured rim or shoulder and use one or two tangent-continuous curves that converge toward the measured frontmost point. Do not turn it into a semicircular capsule or leave a flat nose unless the reference shows one.
- **Hooded:** include a hood only when it is integral to the documented lens state or explicitly requested; otherwise construct the accessory-free barrel.

At either terminal, default to no more than two retained interior boundaries unless each additional step describes a separate visible component and preserves the required painted-edge clearance.

For a convex assembly, record the rim or shoulder station, frontmost station, maximum rim diameter and axial protrusion depth as a percentage of total length. Validate the mechanical rim and convex optical assembly separately; a correct overall bounding box does not justify an oversized dome.

## Ring and material boundaries

Every divider must map to a measured functional or major material boundary. First derive all supported boundaries, then prune those that do not improve recognition at `160 × 100`.

- Preserve their measured, usually uneven axial positions; never make a generic evenly spaced grid.
- Prefer a single line for a semantic boundary. Do not stack lines to suggest ribbing, paint bands, bevel highlights, or photographic contrast.
- Merge or omit boundaries that leave less than two stroke widths of visible clearance at final size.
- Treat a divider beside an exterior shoulder as a topology decision, not a spacing adjustment. When both marks describe the same physical transition, place them on the same axial station and draw only the interior bridge between the upper and lower shoulder junctions; the exterior step supplies the remaining segments. When they describe different transitions, retain both only if the painted gap remains legible at `160 × 100`; otherwise omit the less important divider. Never shift a measured divider or reduce the global stroke width merely to hide a pinched corner.
- Identify at least two model-defining axial cues when the reference provides them, such as a disproportionately wide ring, a distinctive front shoulder, or an asymmetric cluster. Do not invent cues for an inherently simple lens.
- Use an unfilled divider for a major material transition only when it is supported by exact-model reference imagery and materially improves recognition.
- When exposed convex glass occupies a substantial visible section, separate it from the mechanical rim or housing with one clean measured boundary. Classify the physical interface independently of the convex outer surface: use a straight separator when the element seats against a planar rim in the selected elevation, and use a curve only when the interface itself is visibly curved. Apply the declared reference rotation or mirroring to the separator as well as the silhouette. Preserve the real outer silhouette independently; do not create an angular exterior step merely to communicate a material change. Omit secondary reflections, nested glass outlines and near-parallel highlight lines.
- A full-height ring or material divider must join the reconstructed top and bottom profiles at their exact calculated intersections. Do not shorten it to avoid antialias darkening: place the outline and all connected dividers in one compound SVG path so each junction is rasterized as one stroke. The shoulder-aligned bridge above is intentionally shorter because its endpoints are the shoulder junctions rather than the maximum-diameter profile. For a curved glass boundary, use the exact rim/profile intersection as each endpoint and preserve mirrored endpoint coordinates. Leave a gap only when the divider ends beside a physically separate feature rather than on the barrel silhouette.

## Reconstruction

Draft one intentional top profile through the measured stations, then mirror it exactly around `y=50`. Keep constant-diameter barrel spans horizontal and mechanical faces vertical. Use shallow, measured transitions where the product has shallow transitions; a tidy but exaggerated taper is still inaccurate.

A drafting helper may convert a measured top profile into a closed lens outline. Reusing a helper does not justify reusing another lens's station heights, transition depths, terminal shape, or ring positions.

Choose stroke width after the geometry is correct. A narrower stroke may improve apparent weight on a compact or narrow drawing, but must not be used to conceal crowding or incorrect proportions.

## Model-specific quality gate

Create two temporary overlays:

1. Annotate the raw calibrated exact-model reference with the declared state, top and bottom measurements, contour ownership, and every excluded accessory, one-sided component or artefact.
2. Overlay the final outline on a cleaned technical-profile mask containing only approved geometry.

Calculate silhouette overlap against the cleaned mask, not a symmetrised raw photograph. Compare at least five useful cross-sections: mount face, mount shoulder or barrel start, maximum barrel, front rim, and frontmost assembly. Add stations around any model-defining transition.

A recognition-critical station must not differ by more than `5%` of the maximum rendered diameter. Treat this as a local geometry diagnostic, not a reason to preserve photographic noise. If perspective or occlusion makes a station genuinely uncertain, document the uncertainty and use another adequate exact-model view when available.

Reject the draft when:

- the mount or front is visibly pinched relative to the reference;
- a mostly parallel barrel has become an hourglass, barbell, capsule, or long taper;
- a convex front has become a full rounded end rather than a measured cap;
- terminal steps form an unsupported progressive staircase;
- ring dividers form a generic evenly spaced grid;
- the unlabeled silhouette loses model-defining cues that are plainly visible at card size;
- reducing stroke width is being used to disguise faulty geometry.

Finally, place the unlabeled SVG at exactly `160 × 100` beside the correctly rotated or mirrored source evidence. Reject it when mount versus front, the declared state, or the model-defining ring and terminal proportions are not immediately readable, even if the aspect-ratio, station and overlap checks pass.

Also render separate enlarged crops of the mount-end and front-end `20%`. Compare each retained terminal step with the recorded station table and reject an unsupported staircase, pinched external mount, disconnected face or reversed terminal ownership before reviewing the complete lens.

After the overlay passes, run the normal exact-size light/dark, endpoint, symmetry, painted-clearance, generation, and build checks from `SKILL.md`.

## Batch work

For a batch containing unfamiliar geometry, construct and approve one representative from each relevant profile family before extending the approach: compact prime, conventional zoom, long telephoto, protruding front element, or another materially different shape present in the batch.

Share the measurement and drafting method across the family. Never propagate unmeasured station diameters, ring positions, or terminal geometry from the representative to other models.
