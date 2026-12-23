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

test('merges only a validated automation PR at the recorded head', async (t) => {
  const head = '1'.repeat(40)
  const sha = '2'.repeat(40)
  const check = {
    name: 'Validate',
    workflow: 'Validate',
    event: 'pull_request',
    bucket: 'pass',
    state: 'SUCCESS',
  }
  const ready = {
    user: { login: actor },
    head: { sha: head, repo: { full_name: repo }, ref: 'codex/example' },
    base: { repo: { full_name: repo }, ref: 'master' },
    body: 'Example\n\n— Codex',
    state: 'open',
    draft: false,
    mergeable: true,
    mergeable_state: 'clean',
  }
  for (const scenario of [
    { name: 'preview' },
    { name: 'apply', apply: true },
    { name: 'already merged', pr: { merged: true, merge_commit_sha: sha } },
    {
      name: 'different author',
      pr: { user: { login: 'other' } },
      error: /author/,
    },
    { name: 'new head', expected: sha, error: /recorded commit/ },
    { name: 'draft', pr: { draft: true }, error: /not ready/ },
    {
      name: 'blocked branch',
      pr: { mergeable_state: 'blocked' },
      error: /not ready/,
    },
    {
      name: 'only push CI',
      checks: [{ ...check, event: 'push' }],
      error: /validation/,
    },
    {
      name: 'failing additional check',
      checks: [check, { bucket: 'fail' }],
      error: /checks/,
    },
    {
      name: 'requested changes',
      reviews: [{ state: 'CHANGES_REQUESTED' }],
      error: /Review/,
    },
    { name: 'head changed at merge', response: 409, error: /409/ },
  ]) {
    await t.test(scenario.name, async (t) => {
      const argv = process.argv
      t.after(() => {
        process.argv = argv
        t.mock.restoreAll()
        syncBuiltinESMExports()
      })
      process.argv = [
        'node',
        'bot.mjs',
        'merge',
        '42',
        scenario.expected ?? head,
      ]
      if (scenario.name !== 'preview') process.argv.push('--apply')
      const pr = { ...ready, ...scenario.pr }
      const writes = []
      t.mock.method(childProcess, 'execFileSync', (cmd, args) => {
        if (cmd === 'aws') return JSON.stringify({ repo, appId: '6175688' })
        assert.equal(cmd, 'gh')
        assert.equal(args[0], 'pr')
        if (args[1] === 'checks')
          return JSON.stringify(scenario.checks ?? [check])
        assert.equal(args[1], 'view')
        return JSON.stringify({
          headRefOid: head,
          reviewDecision: '',
          latestReviews: scenario.reviews ?? [],
        })
      })
      t.mock.method(crypto, 'sign', () => Buffer.from('test'))
      t.mock.method(console, 'log', () => {})
      t.mock.method(globalThis, 'fetch', async (address, options) => {
        const path = new URL(address).pathname
        if (path === '/app/installations/191853406/access_tokens')
          return Response.json({
            token: 'installation',
            repositories: [{ full_name: repo, private: true }],
            permissions: JSON.parse(options.body).permissions,
          })
        assert.equal(options.headers.Authorization, 'Bearer installation')
        if (path === '/installation/token')
          return new Response(null, { status: 204 })
        if (path === '/repos/' + repo)
          return Response.json({ default_branch: 'master' })
        if (path === '/repos/' + repo + '/pulls/42') return Response.json(pr)
        assert.equal(path, '/repos/' + repo + '/pulls/42/merge')
        assert.equal(options.method, 'PUT')
        writes.push(JSON.parse(options.body))
        if (scenario.response)
          return new Response(null, { status: scenario.response })
        Object.assign(pr, {
          merged: true,
          state: 'closed',
          merged_by: { login: actor },
          merge_commit_sha: sha,
        })
        return Response.json({ merged: true, sha })
      })
      syncBuiltinESMExports()
      const run = import(
        '../scripts/bot.mjs?merge=' + encodeURIComponent(scenario.name)
      )
      if (scenario.error) await assert.rejects(run, scenario.error)
      else await run
      assert.deepEqual(
        writes,
        scenario.apply || scenario.response
          ? [{ sha: head, merge_method: 'merge' }]
          : []
      )
    })
  }
})
