// Never expose the app key or installation token to callers.
import { execFileSync } from 'node:child_process'
import { sign } from 'node:crypto'
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'

const repo = 'wappalyzer/wappalyzer'
const bot = 'wappalyzer-contributions[bot]'
const [action, target, value, file] = process.argv.slice(2)
const git = (...args) => execFileSync('git', args, { encoding: 'utf8' }).trim()
const email = '368049214+' + bot + '@users.noreply.github.com'
if (action === 'commit') {
  assert(target && !value)
  git(
    '-c',
    'user.name=' + bot,
    '-c',
    'user.email=' + email,
    'commit',
    '--author=' + bot + ' <' + email + '>',
    '-m',
    target
  )
  console.log(git('log', '-1', '--format=%h %an %cn'))
  process.exit()
}

async function request(auth, path, method = 'GET', body) {
  const response = await fetch('https://api.github.com' + path, {
    method,
    redirect: 'error',
    signal: AbortSignal.timeout(20000),
    headers: {
      Authorization: 'Bearer ' + auth,
      'User-Agent': 'wappalyzer-contributions',
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(body),
  })
  if (!response.ok)
    throw Error(method + ' ' + path + ' failed: ' + response.status)
  return response.status === 204 ? null : response.json()
}

async function grant() {
  const secret = JSON.parse(
    execFileSync(
      'aws',
      [
        '--profile',
        'wappalyzer',
        '--region',
        'us-east-1',
        'secretsmanager',
        'get-secret-value',
        '--secret-id',
        'wappalyzer-v5/github/contributions',
        '--query',
        'SecretString',
        '--output',
        'text',
      ],
      { encoding: 'utf8' }
    )
  )
  assert(secret.repo === repo && String(secret.appId) === '6175688')
  const now = Math.floor(Date.now() / 1000)
  const data = [
    { alg: 'RS256', typ: 'JWT' },
    { iss: secret.appId, iat: now - 60, exp: now + 300 },
  ]
    .map((x) => Buffer.from(JSON.stringify(x)).toString('base64url'))
    .join('.')
  const jwt =
    data +
    '.' +
    sign('RSA-SHA256', Buffer.from(data), secret.privateKey).toString(
      'base64url'
    )
  const permissions =
    action === 'issue'
      ? { issues: 'write' }
      : { contents: 'write', issues: 'write', pull_requests: 'write' }
  const result = await request(
    jwt,
    '/app/installations/191853406/access_tokens',
    'POST',
    { repositories: ['wappalyzer'], permissions }
  )
  assert(
    result.token &&
      result.repositories?.length === 1 &&
      result.repositories[0].full_name === repo &&
      result.repositories[0].private &&
      Object.keys(permissions).every(
        (key) => result.permissions[key] === 'write'
      )
  )
  return result.token
}
function signed(path) {
  const body = readFileSync(path, 'utf8').trimEnd()
  return body.endsWith('\n— Codex') ? body : body + '\n\n— Codex'
}
function issueInput() {
  assert.equal(process.argv.length, 5)
  assert(target.trim() && target === target.trim() && target.length <= 256)
  assert(!/[\r\n]/.test(target))
  const body = signed(value)
  assert(body.replace(/— Codex$/, '').trim() && body.length <= 65536)
  return { title: target, body }
}
const issue = action === 'issue' ? issueInput() : null
const token = await grant()
const api = (path, method, body) =>
  request(token, '/repos/' + repo + path, method, body)
try {
  if (action === 'check' || action === 'push') {
    const branch = action === 'check' ? 'codex/auth-check' : target
    assert(branch === 'master' || /^codex\/[a-zA-Z0-9._/-]+$/.test(branch))
    if (action === 'push')
      assert.equal(git('log', '-1', '--format=%ae %ce'), email + ' ' + email)
    const url = 'https://github.com/' + repo + '.git'
    assert.equal(git('ls-remote', '--get-url', url), url)
    execFileSync(
      'git',
      [
        '-c',
        'credential.helper=',
        '-c',
        'credential.helper=!f() { if test "$1" = get; then echo username=x-access-token; echo password="$BOT_TOKEN"; fi; }; f',
        '-c',
        'http.extraHeader=',
        '-c',
        'http.followRedirects=false',
        'push',
        ...(action === 'check' ? ['--dry-run'] : []),
        url,
        'HEAD:refs/heads/' + branch,
      ],
      {
        stdio: 'inherit',
        env: {
          ...process.env,
          BOT_TOKEN: token,
          GIT_TERMINAL_PROMPT: '0',
          GIT_ASKPASS: '/usr/bin/false',
        },
      }
    )
    if (action === 'check') {
      await api('/issues?per_page=1')
      await api('/pulls?per_page=1')
      console.log(bot, repo, 'issues, pull requests, contents: write')
    }
  } else if (issue) {
    const created = await api('/issues', 'POST', issue)
    assert(Number.isSafeInteger(created.number) && created.number > 0)
    const path = '/issues/' + created.number
    const saved = await api(path)
    for (const result of [created, saved]) {
      assert(!result.pull_request && result.state === 'open')
      assert.equal(result.user.login, bot)
      assert.equal(result.html_url, 'https://github.com/' + repo + path)
      assert(result.title === issue.title && result.body === issue.body)
    }
    console.log(saved.html_url)
  } else if (action === 'pr') {
    assert(target.startsWith('codex/'))
    const pr = await api('/pulls', 'POST', {
      head: target,
      base: (await api('')).default_branch,
      title: value,
      body: signed(file),
    })
    assert.equal(pr.user.login, bot)
    console.log(pr.html_url)
  } else {
    assert(/^[1-9]\d*$/.test(target))
    const path = '/issues/' + target
    if (action === 'comment') {
      const comment = await api(path + '/comments', 'POST', {
        body: signed(value),
      })
      assert.equal(comment.user.login, bot)
      console.log(comment.html_url)
    } else if (action === 'label') {
      assert(value && value !== 'Acknowledged')
      await api('/labels/' + encodeURIComponent(value))
      console.log(
        (await api(path + '/labels', 'POST', { labels: [value] })).map(
          (l) => l.name
        )
      )
    } else if (action === 'close') {
      assert(!(await api(path)).pull_request)
      console.log((await api(path, 'PATCH', { state: 'closed' })).state)
    } else
      throw Error(
        'Expected check, commit, push, issue, pr, comment, label or close'
      )
  }
} finally {
  await request(token, '/installation/token', 'DELETE')
}
