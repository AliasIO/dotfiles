# Marketing

Use `npm run build:marketing` for local validation. For authorized standalone releases inspect `scripts/deploy-marketing-static.sh` and use `npm run deploy:marketing:static -- --wait` from the approved checkout. Use the protected static plan for coordinated releases.

Preserve analytics, consent, support and advertising settings. Check the apex and www routes, the changed page, runtime configuration and a changed asset against the intended output after invalidation. Verify mobile and desktop behavior. For DNS discrepancies compare delegation and a public resolver as described in the project instructions.
