---
name: wappalyzer-v5-frontend
description: Review, implement and validate Wappalyzer v5 Workspace, public site and shared UI changes in Nuxt, Vue and TypeScript. Use for v5 screens, components, responsive behavior, accessibility and UI regressions.
---

# Wappalyzer v5 frontend

Work from the owning v5 checkout. Keep diagnosis read-only. Read the relevant project scope and inspect the closest existing flow before editing.

## Choose the surface

- Workspace uses `apps/workspace`. Run `npm run dev` on port 3000 (or pass `--port <free-port>` if 3000 is busy in a concurrent session). Choose Local and a seeded identity. Hosted can affect real customer data. Test role, plan and workspace changes with appropriate fixtures.
- The public site uses `apps/site`. Run `npm run dev:site` on port 3300 (or pass `--port <free-port>` if 3300 is busy). Check pre-rendered HTML, links and hydrated behavior for affected routes.
- Shared UI lives in `packages/ui`. Check component stories and both themes where used. Preserve design tokens. Resolve icon names through `UiIcon.vue` and the backing SVG or mask. Use accessible names on icon buttons and test keyboard focus and disclosure state.

Trace the interaction through route, component and contract. For forms keep edits local until the intended submit, including bulk uploads and job creation. Check costs, progress, errors and repeat submissions where applicable. Keep existing data, empty and loading states distinct.

## Verify the change

Run relevant checks from the root. Use `npm run lint:ui` for ownership, `npm run typecheck` for type changes, and affected tests from `playwright.config.ts`. For example, `npm run test:workspace -- research.spec.ts` targets research flows. Before pushing, `npm run check` runs the checks the changed files need. Leave `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH` unset for these, because the full Chrome makes the parallel groups time out. Verify affected interactions at desktop and mobile widths, including overflow and console errors.

Use `npm run build` for Workspace and `npm run build:site` for the public app. Direct Nuxt generation can clear a running dev server's manifest. Follow Git delivery rules. Production rollout belongs to `wappalyzer-v5-operations` only when requested.
