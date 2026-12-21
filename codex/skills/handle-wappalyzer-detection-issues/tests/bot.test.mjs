// Exercise the real CLI with neither AWS access nor a live GitHub write.
import assert from 'node:assert/strict'
import childProcess from 'node:child_process'
import crypto from 'node:crypto'
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { syncBuiltinESMExports } from 'node:module'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import test from 'node:test'

const repo = 'wappalyzer/wappalyzer'
const actor = 'wappalyzer-contributions[bot]'
const url = 'https://github.com/' + repo + '/issues/42'

async function exercise(
  t,
  { title = 'Add detection for Example', body = 'Test', alter, fail } = {}
) {
  const dir = mkdtempSync(join(tmpdir(), 'issue-bot-'))
  const file = join(dir, 'body.md')
  const argv = process.argv
  const calls = []
  const logged = []
  let saved
  writeFileSync(file, body)
  t.after(() => {
    rmSync(dir, { recursive: true })
    process.argv = argv
    t.mock.restoreAll()
    syncBuiltinESMExports()
  })
  process.argv = ['node', 'bot.mjs', 'issue', title, file]
  t.mock.method(childProcess, 'execFileSync', (cmd) => {
    assert.equal(cmd, 'aws')
    return JSON.stringify({ repo, appId: '6175688' })
  })
  t.mock.method(crypto, 'sign', () => Buffer.from('test'))
  t.mock.method(console, 'log', (msg) => logged.push(msg))
  t.mock.method(globalThis, 'fetch', async (address, options) => {
    const path = new URL(address).pathname
    calls.push(options.method + ' ' + path)
    assert.equal(new URL(address).hostname, 'api.github.com')
    assert.equal(options.redirect, 'error')
    if (path === '/app/installations/191853406/access_tokens') {
      const request = JSON.parse(options.body)
      assert.deepEqual(request.repositories, ['wappalyzer'])
      assert.deepEqual(request.permissions, { issues: 'write' })
      return Response.json({
        token: 'installation',
        repositories: [{ full_name: repo, private: true }],
        permissions: request.permissions,
      })
    }
    assert.equal(options.headers.Authorization, 'Bearer installation')
    if (path === '/installation/token')
      return new Response(null, { status: 204 })
    if (path === '/repos/' + repo + '/issues') {
      if (fail) return new Response(null, { status: 403 })
      const submitted = JSON.parse(options.body)
      assert.deepEqual(Object.keys(submitted).sort(), ['body', 'title'])
      saved = {
        ...submitted,
        user: { login: actor },
        state: 'open',
        number: 42,
        html_url: url,
      }
      return Response.json(saved)
    }
    assert.equal(path, '/repos/' + repo + '/issues/42')
    return Response.json({ ...saved, ...alter })
  })
  syncBuiltinESMExports()
  const run = import('../scripts/bot.mjs?test=' + encodeURIComponent(t.name))
  if (alter || fail || !title.trim() || !body.trim() || title.includes('\n')) {
    await assert.rejects(run)
    assert.deepEqual(logged, [])
  } else {
    await run
    assert.deepEqual(logged, [url])
    assert.equal(saved.title, title)
    assert.equal(saved.body, 'Test\n\n— Codex')
  }
  if (!title.trim() || !body.trim() || title.includes('\n')) {
    assert.deepEqual(calls, [])
  } else {
    assert.deepEqual(calls, [
      'POST /app/installations/191853406/access_tokens',
      'POST /repos/' + repo + '/issues',
      ...(fail ? [] : ['GET /repos/' + repo + '/issues/42']),
      'DELETE /installation/token',
    ])
  }
}

test('creates a signed issue and verifies it before reporting', (t) =>
  exercise(t))
test('preserves a single signature', (t) =>
  exercise(t, { body: 'Test\n\n— Codex\n' }))
test('refuses an empty issue', (t) => exercise(t, { body: '   ' }))
test('rejects multiline titles before credential access', (t) =>
  exercise(t, { title: 'one\ntwo' }))
test('revokes the grant after a failed POST without retry', (t) =>
  exercise(t, { fail: true }))
test('rejects a different author', (t) =>
  exercise(t, { alter: { user: { login: 'other' } } }))
test('rejects a changed issue body', (t) =>
  exercise(t, { alter: { body: 'unsigned' } }))
test('rejects an unexpected repository', (t) =>
  exercise(t, {
    alter: { html_url: 'https://github.com/example/example/issues/42' },
  }))
