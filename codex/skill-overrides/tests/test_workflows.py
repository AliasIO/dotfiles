"""Behavior checks for local discovery and side-effect-free inspection."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.env = dict(os.environ, HOME=str(self.home), GIT_OPTIONAL_LOCKS='0',
                        PATH=str(self.home) + os.pathsep + os.environ['PATH'])

    def execute(self, *args, ok=True):
        result = subprocess.run(args, cwd=ROOT, env=self.env, text=True,
                                capture_output=True, timeout=20)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        else:
            self.assertNotEqual(result.returncode, 0)
        return result.stdout

    def fake_command(self, name, body):
        script = self.home / name
        script.write_text('#!/bin/sh\n' + body)
        script.chmod(0o700)

    def test_release_inspect_default_checkout_and_git_reads(self):
        repo = self.home / 'Projects/wappalyzer/extension'
        (repo / 'src').mkdir(parents=True)
        (repo / '.git').mkdir()
        manifest = repo / 'src/manifest.json'
        manifest.write_text('{"version":"1.2.3"}')
        self.fake_command('git', '''echo "$*" >> "$HOME/commands"
case "$1" in
  branch) echo master ;;
  rev-parse) echo origin/master ;;
  rev-list) echo "0 0" ;;
  log|status) ;;
  *) exit 2 ;;
esac
''')
        args = [sys.executable, '-B', 'skills/release-wappalyzer-extension/scripts/prepare_release.py', 'inspect']
        output = self.execute(*args)
        self.assertIn(f'Repo: {repo}', output)
        self.assertIn('1.2.4', output)
        self.assertEqual((self.home/'commands').read_text().splitlines(), [
            'branch --show-current', 'rev-parse --abbrev-ref --symbolic-full-name @{upstream}',
            'rev-list --left-right --count HEAD...origin/master', 'log --format=%H --grep=^Build v -n 1',
            'status --short --untracked-files=no'])
        self.execute(*args, '--safari', ok=False)
        self.assertEqual(manifest.read_text(), '{"version":"1.2.3"}')
        self.assertEqual(set(repo.iterdir()), {repo/'.git', repo/'src'})

    def test_issue_parser_stays_offline(self):
        self.fake_command('gh', 'echo "$*" >> "$HOME/commands"\nexit 1\n')
        result = self.execute('node', 'skills/handle-wappalyzer-detection-issues/scripts/fetch_issues.mjs',
                              '--url', 'https://github.com/example/project/issues/9', '--dry-run')
        self.assertEqual(json.loads(result)['issue'], 9)
        self.assertFalse((self.home/'commands').exists())

    def test_scoped_links_require_exact_untracked_exclusion(self):
        work = self.home/'repo'
        (work/'app').mkdir(parents=True)
        self.execute('git', 'init', '-q', str(work))
        source = self.home/'AGENTS.md'
        source.write_text('Scoped rules')
        link = work/'app/AGENTS.md'
        path = self.home/'manifest.json'
        item = dict(source='AGENTS.md', destination='app/AGENTS.md', repository='.', exclude='/app/*')
        def save():
            path.write_text(json.dumps(dict(version=1, roots=dict(workspace=str(work),
                                       canonical=str(self.home)), links=[item])))
        args = ['node', 'projects/wappalyzer/scripts/manage-agent-links.js', '--manifest', path]
        save()
        self.execute(*args, '--apply', ok=False)
        item['exclude'] = '/app/AGENTS.md'
        save()
        self.execute(*args, '--check', ok=False)
        self.assertFalse(link.exists())
        self.execute(*args, '--apply')
        self.execute(*args, '--check')
        self.assertTrue(link.samefile(source))
        self.assertEqual(self.execute('git', '-C', work, 'status', '--porcelain'), '')
        self.execute('git', '-C', work, 'add', '-f', 'app/AGENTS.md')
        self.execute(*args, '--apply', ok=False)
        self.assertTrue(link.samefile(source))
