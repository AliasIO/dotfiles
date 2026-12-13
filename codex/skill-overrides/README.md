# Codex maintenance

Run `python3 -B ~/Projects/dotfiles/codex/check.py` for a local read-only audit. Use Python 3.11+, Node, Git and either PyYAML or Ruby/Psych. The audit checks instruction discovery, Git exclusions, skill links, metadata, local references, repository scripts, key runbooks, installed overrides and disable settings. It exercises release inspection, detection source loading, issue parsing and the legacy dependency check without fetching or changing repositories. Cached plugin counts include inactive versions. The audit cannot prove which skills a running session loaded or verify live deployments.

## Ownership

- Edit global and project instructions under `codex/`. The discovery links stay outside project history. For Wappalyzer use `projects/wappalyzer/scripts/manage-agent-links.js --check` and `manage-skill-links.js --check` with Node. For ISO100 scopes pass `--manifest projects/iso100/agent-links.json` to the agent link manager. Use `--apply` after reviewing the link changes.
- Project skills live in `codex/skills/<name>`. Link each directory into `~/.codex/skills`. Preserve any existing independent installation before switching it to a link. Wappalyzer's skill manifest covers Wappalyzer skills only.
- Personal customizations in `payloads/personal` and `payloads/shared` retain hashes of reviewed versions. Edit the canonical payload, review the actual installed change, retain the prior applied hash in `previous_applied_sha256` and update `applied_sha256`. Never accept unknown content just to get a green check.
- Leave platform and plugin files vendor-managed by default. The sole plugin override narrows Figma SwiftUI selection to actual design translation. Only a known source fingerprint can receive the reviewed replacement. Version changes alone do not require copying updated vendor files. A changed entrypoint requires a fresh review. Absent plugins are never installed.
- Both KPI skills stay available. The current Data plugin uses them for metric design and readouts. Disable Stripe Projects and Stripe Directory by path in Codex settings. Keep their packages and connectors intact. The five personal retirements retain their merged workflows in copywriting, CRO and SEO audit. Personal onboarding is distinct from Data onboarding.

## Refresh

From this directory inspect `python3 -B apply.py check`. After reviewing the proposed changes, run `python3 -B apply.py apply` and `python3 -B apply.py verify`. Recheck after updates. A new plugin version may introduce new paths for disabled entries or restore a vendor description. Restart Codex to refresh discovery. No recurring task is installed.

The managed retirement block in `~/.codex/config.toml` is regenerated from `retired.json`. Keep independent settings outside that block. The updater rejects conflicting enablement, unsafe targets and concurrent edits. It backs up changed payloads under `~/.codex/skill-override-backups` and saves the prior private settings and any retired personal directories under `~/.codex/retired-skills`. Never commit these backups. If a settings update fails after payload installation, the payload backup remains available. Restore only the intended paths and reconcile newer edits before undoing a change.

## Tests

Run `python3 -B -m unittest discover -s tests -v`. Fixtures exercise unknown fingerprints, version changes, rollback, configuration preservation, offline inspection and exact scoped exclusions. For an individual entry use `python3 -B quick_validate.py /path/to/skill --links`. The validator checks local Markdown targets outside examples. It does not verify remote URLs or anchors.
