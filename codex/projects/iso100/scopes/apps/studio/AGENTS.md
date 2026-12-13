# Studio

Read the public portfolio guidance in `~/Projects/dotfiles/codex/projects/iso100/scopes/packages/portfolio-renderer/AGENTS.md` for editor work.

## Layout Editor

- When the user asks to open or show "the lab," default to the local Portfolio Cover Lab at `http://127.0.0.1:3000/dev/portfolio-cover-lab` unless they identify a different lab. Start it with `npm run dev --workspace=@iso100/studio -- --host 127.0.0.1 --port 3000`, then open that route. It is the dev-only page headed `Local cover lab`, backed by `apps/studio/nuxt/app/components/studio/DevPortfolioCoverLab.vue`; do not substitute the Studio dashboard or the static renderer fixture.
- Treat layout editor cover previews as representative scaled versions of the public portfolio page, not abstract placeholders.
- Preserve the public page's visual contract in the editor: cover size/aspect ratio, hero height, page background color, image crop, tint or overlay color, text color, font family, font weight, approximate font scale, text alignment, text position, spacing, gallery proportions, and visible section balance.
- Cover image cropping must use the same focus-point behavior as the public page across all cover sizes and layout presets. If a photographer sets a focus point, the editor preview, preset thumbnails, and published portfolio should all crop around the same focal area.
- Preset buttons may stay as abstract grey blocks and skeleton bars. They should be static preset diagrams and must not change based on the selected photo, selected font, real title text, or other current portfolio context. Their fixed cover size, page/background balance, overlay/tint tone, text-block proportions, text positioning, gallery-grid proportions, and focus-point crop implication must still be representative of the published layout.
- If public portfolio rendering changes for a layout style, update the editor preview and preset thumbnail representation at the same time.
- When validating layout-editor changes, compare the editor preview against the rendered public portfolio at desktop and mobile widths. The preview does not need to be pixel-identical, but the proportions, typography, color treatment, crop/focus behavior, and placement must be faithful.
