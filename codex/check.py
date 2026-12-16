#!/usr/bin/env python3
"""Audit the local agent installations (Codex, Claude Code, Antigravity) without fetching, installing or writing."""
import ast
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tomllib

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
OVERRIDES = ROOT / 'skill-overrides'
sys.path.insert(0, str(OVERRIDES))
import quick_validate as validator

HOME = Path.home()
CODEX = HOME / '.codex'
CLAUDE = HOME / '.claude'
AGY_PLUGIN = HOME / '.gemini/config/plugins/dotfiles'
PROJECTS = HOME / 'Projects'
WAPP = PROJECTS / 'wappalyzer'
MANAGER = ROOT / 'projects/wappalyzer/scripts'
errors = []


def require(condition, message):
    if not condition:
        errors.append(str(message))


def run(*args):
    try:
        result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True,
                                env=dict(os.environ, GIT_OPTIONAL_LOCKS='0',
                                         PYTHONDONTWRITEBYTECODE='1'), timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        errors.append(str(exc))
        return ''
    require(result.returncode == 0, f"{args[0]} {args[1]} failed\n{result.stderr}{result.stdout}")
    return result.stdout


def check_link(link, source):
    require(link.is_symlink() and source.exists() and link.resolve() == source.resolve(),
            f'Expected {link} -> {source}')


def check_links():
    check_link(CODEX / 'AGENTS.md', ROOT / 'AGENTS.md')
    check_link(CLAUDE / 'CLAUDE.md', ROOT / 'AGENTS.md')
    plugin_manifest = AGY_PLUGIN / 'plugin.json'
    require(plugin_manifest.is_file(), f'Missing {plugin_manifest}')
    if plugin_manifest.is_file():
        json.loads(plugin_manifest.read_text())
    check_link(AGY_PLUGIN / 'rules/AGENTS.md', ROOT / 'AGENTS.md')
    check_link(AGY_PLUGIN / 'skills', ROOT / 'skills')
    for src in (ROOT / 'projects').glob('*/AGENTS.md'):
        check_link(PROJECTS / src.parent.name / 'AGENTS.md', src)
    scopes = set()
    for manifest in (ROOT / 'projects').glob('*/agent-links.json'):
        run('node', MANAGER / 'manage-agent-links.js', '--check', '--manifest', manifest)
        scopes.update(manifest.parent / item['source'] for item in json.loads(manifest.read_text())['links'])
    for src in (ROOT / 'projects').glob('*/scopes/**/AGENTS.md'):
        require(src in scopes, f'Unregistered scope {src}')
    run('node', MANAGER / 'manage-skill-links.js', '--check')
    for folder in (ROOT / 'skills').iterdir():
        if folder.is_dir():
            require((folder / 'SKILL.md').is_file(), f'Missing skill entrypoint in {folder}')
            check_link(CODEX / 'skills' / folder.name, folder)
            check_link(CLAUDE / 'skills' / folder.name, folder)


def check_metadata(entry):
    ok, message = validator.validate_skill(entry.parent, check_links=True)
    if not ok:
        return f'{entry}: {message}'


def check_docs():
    skills = CODEX / 'skills'
    entries = list(skills.glob('*/SKILL.md')) + list(skills.glob('.system/*/SKILL.md'))
    cached = {p.resolve() for p in (CODEX / 'plugins/cache').glob('*/*/*/skills/*/SKILL.md')}
    with ThreadPoolExecutor(max_workers=6) as pool:
        errors.extend(filter(None, pool.map(check_metadata, entries + sorted(cached))))
    print(f'Checked {len(entries)} personal/system and {len(cached)} cached skill entries (including inactive versions).')
    docs = {ROOT / 'AGENTS.md', OVERRIDES / 'README.md'}
    docs.update((ROOT / 'projects').rglob('*.md'))
    for directory in [p.parent for p in entries] + [skills / '_shared']:
        docs.update(directory.rglob('*.md'))
    for p in docs:
        content = p.read_text()
        for missing in validator.missing_links(p, content):
            errors.append(f'{p}:{missing}')
        for path in re.findall(r'`((?:\$HOME|~|/Users/elbert)/Projects/[\w./-]+)`', content):
            require(Path(path.replace('$HOME', '~')).expanduser().exists(), f'{p}: missing {path}')
        for path in re.findall(r'`((?:\$HOME|~|/Users/elbert)/Sites/[\w./-]+)`', content):
            errors.append(f'{p}: obsolete checkout {path}')
    print(f'Checked references in {len(docs)} local Markdown files.')


def check_commands():
    commands = {
        WAPP / 'v5': 'dev dev:site build build:site test:workspace lint:ui typecheck',
        WAPP / 'extension': 'validate build:release',
        PROJECTS / 'iso100': ('build build:studio build:marketing backend:cleanup backend:status '
                              'deploy:studio:static deploy:marketing:static prepare:gear-artwork-drafts '
                              'generate:gear-artwork-drafts check:gear-artwork-drafts preview:gear-artwork-drafts '
                              'promote:gear-artwork-drafts check:gear-artwork test:gear-artwork'),
        PROJECTS / 'iso100/packages/portfolio-renderer': 'generate:sample verify:sample',
        PROJECTS / 'alias.io': 'build diff',
        PROJECTS / 'bloomscout': 'deploy',
    }
    for repo, required in commands.items():
        scripts = json.loads((repo / 'package.json').read_text())['scripts']
        for name in required.split():
            require(name in scripts, f'{repo} missing script {name}')
    for repo, paths in {
        WAPP / 'v5': ('docs/cutover-playbook.md', 'docs/migration.md', 'infrastructure/operations/README.md',
                      'docs/decisions/2026-12-05-detection-source-updates.md', 'packages/ui/src/UiIcon.vue',
                      'packages/contracts/src/detection-source.json', '.github/workflows/detection-sources.yml'),
        PROJECTS / 'iso100': ('docs/backend-migration.md', 'docs/deployment-cleanup.md',
                              'docs/gear-artwork-demand.md', 'scripts/backend/static_release.py',
                              'scripts/deploy-marketing-static.sh', 'scripts/deploy-studio-static.sh'),
        PROJECTS / 'notepile': ('docs/sharing-policy.md',),
        PROJECTS / 'pente': ('Pente/PenteAI.swift', 'Scripts/pente_ai_version_bench.py'),
    }.items():
        for path in paths:
            require((repo / path).is_file(), f'Missing {repo / path}')
    for folder in (ROOT / 'skills', ROOT / 'projects', OVERRIDES):
        for path in folder.rglob('*'):
            if path.suffix in ('.js', '.mjs'):
                run('node', '--check', path)
            elif path.suffix == '.py':
                ast.parse(path.read_text(), str(path))
            elif path.suffix == '.json':
                json.loads(path.read_text())
    args = tomllib.loads((CODEX / 'config.toml').read_text())['mcp_servers']['chrome-devtools']['args']
    binary = Path(args[args.index('--executablePath') + 1])
    require(binary.is_file() and os.access(binary, os.X_OK), f'Missing browser {binary}')


def inspect():
    release = run(sys.executable, '-B', 'skills/release-wappalyzer-extension/scripts/prepare_release.py', 'inspect')
    require(f"Repo: {WAPP / 'extension'}" in release, 'Extension inspection used the wrong repository')
    capture = run('node', 'skills/add-wappalyzer-technology/scripts/capture-evidence.js',
                  '--repo', WAPP, '--extension', WAPP / 'extension', '--url', 'https://example.com', '--dry-run')
    require(json.loads(capture or '{}').get('technologyCount', 0) > 0, 'Detection loader failed')
    issue = run('node', 'skills/handle-wappalyzer-detection-issues/scripts/fetch_issues.mjs',
                '--repo', 'wappalyzer/wappalyzer', '--issue', '1', '--dry-run')
    require(json.loads(issue or '{}').get('issue') == 1, 'Issue parser failed')
    run('node', 'skills/deploy-wappalyzer/scripts/sync-dependencies.mjs', '--check')


if __name__ == '__main__':
    for check in (check_links, check_docs, check_commands, inspect):
        try:
            check()
        except (OSError, ValueError, SyntaxError, KeyError, IndexError) as exc:
            errors.append(f'{check.__name__}: {exc}')
    run(sys.executable, '-B', OVERRIDES / 'apply.py', 'verify')
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        sys.exit(1)
    print('OK: links, local commands, inspection helpers, overrides and disable settings.')
