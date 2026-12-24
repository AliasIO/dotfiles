# Extension Release Workflow

## Repository

- Checkout: `$HOME/Projects/wappalyzer/extension`
- Required branch: `master`
- Required upstream: `origin/master`
- Canonical version: `src/manifest.json`

## Mode Contract

### Inspect

Read local state only. Do not fetch, pull, edit, build, commit, tag, push, or upload. Ahead/behind values use cached `origin/master` refs and must be labeled accordingly.

### Prepare

Require clean tracked files and the expected branch/upstream. Fetch `origin master` and tags, stop on divergence, and fast-forward local `master` when behind. If local is ahead, defer the push. Then:

1. Select an explicit numeric `x.y.z` version or patch-bump the manifest version.
2. Reject an existing tag.
3. Update `src/manifest.json`.
4. Run `yarn build:release`.
5. Verify the Chromium/Firefox, Edge, and AMO source ZIPs.
6. Run `yarn build:safari` unless `--no-safari` was passed.
7. Generate the changelog.
8. Record the base commit, tracked-diff digest, and SHA-256 digest of every ZIP, changelog, and Safari project in `build/.release-preparation.json`.

Never commit, tag, or push in Prepare mode. Leave the validated local state for review or a later explicit Release.

### Release

Use only after an explicit release request. Consume a prepared state only when its base commit, manifest version, tracked diff, requested version, Safari choice, artifact set, and artifact digests still match. Otherwise require a clean tree and prepare first.

Refresh remote refs before publication. Stop if `origin/master` advanced or diverged. Use the contributions bot helper to create `Build vX.Y.Z`, then tag the commit locally as `vX.Y.Z`. The bot helper atomically pushes `master` and the tag with its repository-scoped token. Verify both remote refs before clearing the preparation record. Then use the contributions bot to create a GitHub Release with the generated changelog verbatim as its notes, without an agent signature. Stage tracked changes only; never sweep unrelated untracked files into the release commit.

Release mode covers the Git commit, tag, push, and GitHub Release. Browser-store submissions are separate. If GitHub Release creation fails after the tag is published, rerun `release --version X.Y.Z` with the generated changelog still in `build/`. The retry verifies the existing tag and accepts an existing Release only when its published notes match.

## Build Outputs

- Chrome and Firefox: `build/webextension-v3.zip`
- Firefox AMO source review: `build/amo-source.zip`
- Microsoft Edge: `build/webextension-edge.zip`; its packaged manifest omits `background.scripts`
- Changelog: `build/changelog-vX.Y.Z.md`
- Safari Mac app project: `build/safari/`. To submit it, open it in Xcode, choose Product > Archive, then Distribute App > App Store Connect. Build numbers come from the version. Set `SAFARI_BUILD_REVISION` to upload the same version again.

`bin/build.js` keeps `build/` limited to uploadable artifacts (and active release-preparation files), removing historic builds and intermediate binaries.

For explicit local store uploads/submissions outside this skill, `bin/submit-stores.js` (`yarn submit`, `yarn submit:dry-run`, `yarn submit --upload-only`) supports Chrome Web Store, Firefox AMO (with `amo-source.zip`), Microsoft Edge Add-ons, and Safari/App Store Connect using `~/.codex/secrets/wappalyzer-extension-stores.json`.

Keep the canonical manifest background block compatible with Chrome and Firefox.

## Changelog

During preparation, compare the previous `Build v...` marker with current `HEAD`.

Scan non-merge commits whose subjects begin with `add`, `update`, or `fix`, case-insensitively. Derive names from changes to `src/technologies/*.json`:

- emit `ADD` for a new technology key
- emit `FIX` for a changed existing key
- ignore removals and non-technology changes
- format exactly as `* \`ADD\` Name detection` or `* \`FIX\` Name detection`
- Sort the complete rendered lines lexicographically before writing the changelog so all `ADD` entries precede all `FIX` entries and names are alphabetical within each group.

## Handoff

Report the selected mode, version, local synchronization, commands, artifacts, changelog entries, and Safari status. In Release mode also report the commit and tag. State explicitly that store upload was not performed.
