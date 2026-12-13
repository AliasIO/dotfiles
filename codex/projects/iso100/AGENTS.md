# ISO100

Use US English for UI, documentation, code-facing labels and public copy, except for quotes and proper names. Work on `master`. Do not create feature branches unless explicitly requested. If the remote advances, rebase carefully while preserving unrelated edits.

## Product Direction

- Treat ISO100 as a portfolio-first photography service, not a generic website builder, social network, client-delivery suite, or photographer business-management platform.
- Favor decisions that improve public portfolio quality, image presentation, simple publishing, and clear free-vs-paid upgrade boundaries.
- Keep the product direction aligned with `/Users/elbert/Projects/iso100/docs/product-plan.md`; update that document when changing durable product assumptions instead of scattering product notes elsewhere.
- Use direct buyer language for public copy. Avoid meta commentary about page formats or internal positioning work.

## Design Direction

- ISO100-owned surfaces should feel minimal, industrial, precise, and image-led.
- Use white, black, and accent `#ff4b5e` as the core ISO100 brand palette unless the user explicitly changes the direction.
- Avoid decorative rounded cards, rounded inputs, pill buttons, gradients, shadows, glassmorphism, blobs, and soft SaaS styling on ISO100 brand/product surfaces. Functional contrast scrims, transparency indicators, and narrowly specified legibility shadows are allowed when required by an authoritative rendering contract.
- Create hierarchy with spacing, borders, alignment, scale, contrast, and strong image presentation.
- Do not let ISO100 chrome compete with photographer work; photos should remain the visual focus.

## Photographer-owned surfaces

Keep public portfolios neutral, image-led and free of ISO100 chrome. Only free portfolios have the branded `Made with ISO100` footer. Paid and custom-domain portfolios have no branding unless the photographer explicitly enables it. Apply the renderer scope to public output and Studio previews. Preserve desktop and mobile parity. For “the lab” follow `scopes/apps/studio/AGENTS.md` under the canonical instructions.

## Architecture

- The current workspace uses `apps/marketing/nuxt` for the Nuxt/Vue marketing site, `apps/studio/nuxt` for the logged-in Nuxt/Vue Studio, `packages/api` for Lambda API handlers, `packages/contracts` for the OpenAPI contract, and `packages/portfolio-renderer` for static public portfolio output.
- Root CDK manages AWS infrastructure including S3, CloudFront, ACM, Cognito, API Gateway, Lambda, DynamoDB, SQS, and supporting services. Production public DNS is authoritative in Cloudflare with `externalDns: true`; Route 53 constructs remain compatibility abstractions and are not the current production DNS control plane.
- Use `AWS_PROFILE=iso100 AWS_REGION=us-east-1` for AWS commands. The profile must resolve to account `799414939380` through an assumed role whose name contains `ISO100`; never run project commands with AWS root credentials. Stop before any AWS mutation if the identity check fails.
- Treat `iso100.app` and `www.iso100.app` as CloudFront-backed marketing domains and `studio.iso100.app` as the logged-in product domain.
- Continue using Nuxt, Vue 3, TypeScript, the shared shadcn-vue-derived UI package, and Tailwind for web clients, with native SwiftUI for iOS.
- Keep core business logic out of Nuxt server routes. The web clients and iOS app should be peer clients of the same versioned HTTPS API.

## Domain Model

- Keep ISO100-owned product surfaces separate from photographer public surfaces:
  - `iso100.app` for the marketing site.
  - `studio.iso100.app` for the logged-in product.
  - `api.iso100.app` for the versioned API.
  - `auth.iso100.app` if Cognito Hosted UI needs a dedicated domain.
  - `username.iso100.photos` for free public photographer portfolios. Treat matching `username.iso100.app` hosts as legacy redirects only.
  - `preview.iso100.app` for controlled portfolio previews.
  - `uploads.iso100.app` for signed browser upload targets.
  - `media.iso100.app` for first-party media delivery where configured.
  - `domains.iso100.app` as the Cloudflare for SaaS fallback target for paid custom domains.
  - Custom domains for paid public portfolio surfaces.
- Logged-in account, billing, destructive actions, and admin flows should stay on ISO100-controlled application domains, not on user subdomains or custom domains.
- Backend validation must be authoritative for public username/subdomain reservation; frontend validation can mirror it only for user experience.

## Web Workflow

- For `PhosphorIcon` changes verify the corresponding `ph-` symbol in each affected app's `public/assets/phosphor-icons.svg`. Audit component usages against the sprite before build or deployment. Missing symbols can fail silently.
- Mark new shared-account resources as ISO100-owned. Use `$iso100-gear-artwork` for calibrated gear drawings, draft manifests and promotions.

- Build the marketing app with `npm run build:marketing` and the Studio app with `npm run build:studio`.
- Root `npm run build` runs the design-system registry check and TypeScript validation; it does not build either Nuxt app.
- Regenerate and verify the public renderer sample with `npm --prefix packages/portfolio-renderer run generate:sample` and `npm --prefix packages/portfolio-renderer run verify:sample` when renderer behavior changes.
- Keep CDK and static deploy paths aligned with `apps/marketing/nuxt/.output/public`, `apps/studio/nuxt/.output/public`, and the portfolio renderer output.
- For visual changes, verify the rendered page in a browser or with a screenshot flow when practical, especially across light/dark behavior and mobile widths.

## DNS And Deploy Checks

Use `$iso100-deployment` for approved releases, verification, rollback planning and required local cleanup. See `docs/deployment-cleanup.md` for retention and restoration. Preserve live and rollback packages, private evidence and the recovery store.

- Do not deploy, republish, invalidate production caches, or otherwise mutate live ISO100 infrastructure unless the user explicitly asks for that action in the current request. Prior deploy approval from earlier turns does not carry forward. If the user asks to implement or fix something without saying to deploy, stop after local verification, commit, and push.
- Permission to deploy code, infrastructure, or static applications never authorizes republishing existing customer portfolios. Do not trigger customer publishes, no-op saves followed by publishes, support act-as publishes, bulk republishing, or publish rollbacks unless the user separately and explicitly requests that exact customer-portfolio action in the current request. Do not use a customer publish as deployment verification. When renderer changes require republishing to affect existing sites, deploy the code only, report that existing portfolio HTML remains unchanged, and ask for separate authorization before republishing any customer portfolio.
- Before any authorized AWS mutation, verify `aws sts get-caller-identity --profile iso100` returns the expected account through a non-root assumed role whose name contains `ISO100`; refuse root or unexpected identities.
- DNS and AWS output values can drift. Re-check live AWS and public DNS before giving a current operational answer.
- When local DNS disagrees with expected delegation, compare `dig +trace NS iso100.app` with at least one public resolver such as `1.1.1.1`, `8.8.8.8`, or `9.9.9.9` before concluding propagation is incomplete.
- If the in-app browser is unreliable for previewing the live site, use a direct browser/screenshot fallback rather than guessing from deployed files.
