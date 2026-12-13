# Studio

Use `npm run build:studio` for local validation. For authorized standalone releases inspect `scripts/deploy-studio-static.sh` and use `npm run deploy:studio:static` from the approved checkout. Follow the coordinated plan instead for protected releases.

Check the API/auth origins and preserve existing runtime settings. An empty override can disable an integration. Keep the previous generation of hashed chunks usable. Wait for the reported CloudFront invalidation, then compare live HTML and changed assets to the pinned build and check `studioRelease` against the intended revision. Verify affected desktop and mobile paths without saving, publishing or acting as a customer.
