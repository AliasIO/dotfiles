#!/usr/bin/env node

const fs = require('fs')
const os = require('os')
const path = require('path')
const { tableRecords } = require('./leveldb-table')

const LEVELDB_DIR = path.join(
  os.homedir(),
  'Library',
  'Application Support',
  'crisp-app-desktop',
  'Local Storage',
  'leveldb'
)

function fail(message) {
  console.error(message)
  process.exit(1)
}

function usage() {
  console.error(
    [
      'Usage:',
      "  node scripts/fetch-crisp-conversation.js '<crisp-url>' [--json] [--limit N|all] [--include-contact] [--dry-run]",
      '  node scripts/fetch-crisp-conversation.js <website_id> <session_id> [--json] [--limit N|all] [--include-contact] [--dry-run]',
      '  node scripts/fetch-crisp-conversation.js --list [--website <website_id>] [--pages N] [--resolved] [--json] [--include-contact]',
    ].join('\n')
  )
  process.exit(1)
}

function parseArgs(argv) {
  const options = {
    dryRun: false,
    includeContact: false,
    json: false,
    limit: 50,
    list: false,
    pages: 1,
    resolved: false,
    websiteId: '',
  }
  const positional = []

  for (let index = 0; index < argv.length; index += 1) {
    const arg = argv[index]

    if (arg === '--json') {
      options.json = true
      continue
    }

    if (arg === '--dry-run') {
      options.dryRun = true
      continue
    }

    if (arg === '--include-contact') {
      options.includeContact = true
      continue
    }

    if (arg === '--list') {
      options.list = true
      continue
    }

    if (arg === '--resolved') {
      options.resolved = true
      continue
    }

    if (arg === '--website') {
      const value = argv[index + 1]
      if (!value) fail('Missing value for --website')
      options.websiteId = value
      index += 1
      continue
    }

    if (arg === '--pages') {
      const value = argv[index + 1]
      const pages = Number.parseInt(value, 10)
      if (!Number.isInteger(pages) || pages < 1 || pages > 10) {
        fail('--pages must be an integer between 1 and 10')
      }
      options.pages = pages
      index += 1
      continue
    }

    if (arg === '--limit') {
      const value = argv[index + 1]

      if (!value) {
        fail('Missing value for --limit')
      }

      if (value === 'all') {
        options.limit = null
        index += 1
        continue
      }

      const limit = Number.parseInt(value, 10)

      if (!Number.isInteger(limit) || limit < 1) {
        fail('--limit must be a positive integer')
      }

      options.limit = limit
      index += 1
      continue
    }

    if (arg === '--help' || arg === '-h') {
      usage()
    }

    positional.push(arg)
  }

  if (options.list ? positional.length > 0 : positional.length !== 1 && positional.length !== 2) {
    usage()
  }

  return { options, positional }
}

function parseTarget(positional) {
  if (positional.length === 2) {
    return {
      websiteId: positional[0],
      sessionId: positional[1],
    }
  }

  const input = positional[0]
  const match = input.match(
    /https?:\/\/app\.crisp\.chat\/website\/([^/]+)\/inbox\/(session_[^/?#]+)/
  )

  if (!match) {
    fail('Could not parse a Crisp website/session pair from the provided argument')
  }

  return {
    websiteId: match[1],
    sessionId: match[2],
  }
}

function listCredentialFiles(directory) {
  let entries

  try {
    entries = fs.readdirSync(directory, { withFileTypes: true })
  } catch (error) {
    fail(`Could not read Crisp desktop storage at ${directory}`)
  }

  return entries
    .filter(
      (entry) =>
        entry.isFile() &&
        (entry.name.endsWith('.ldb') || entry.name.endsWith('.log'))
    )
    .map((entry) => path.join(directory, entry.name))
    .sort((left, right) => {
      const leftStat = fs.statSync(left)
      const rightStat = fs.statSync(right)

      return rightStat.mtimeMs - leftStat.mtimeMs
    })
}

function extractSessions(directory) {
  const files = listCredentialFiles(directory)
  const sessions = []
  const seen = new Set()
  const pattern =
    /user_session[\s\S]{0,400}?"identifier":"([^"]+)","key":"([^"]+)"/g

  for (const file of files) {
    let text

    try {
      const buffer = fs.readFileSync(file)
      text = file.endsWith('.ldb')
        ? tableRecords(buffer).map(([key, value]) => key.toString('latin1') + value.toString('latin1')).join('\n')
        : buffer.toString('latin1')
    } catch (error) {
      continue
    }

    // LevelDB logs can contain several historical values in one file.
    // Prefer later records, but validate candidates rather than trusting mtime.
    for (const match of [...text.matchAll(pattern)].reverse()) {
      const identity = JSON.stringify([match[1], match[2]])
      if (!seen.has(identity)) {
        seen.add(identity)
        sessions.push({ identifier: match[1], key: match[2] })
      }
    }
  }

  if (!sessions.length) {
    throw new Error('Could not find a local Crisp desktop user_session')
  }
  return sessions
}

async function fetchJson(url, headers) {
  const response = await fetch(url, { headers })
  const body = await response.text()

  let payload = null

  if (body) {
    try {
      payload = JSON.parse(body)
    } catch (error) {
      payload = null
    }
  }

  if (!response.ok) {
    const error = new Error(`${response.status} ${response.statusText || 'Request failed'} for ${url}`)
    error.status = response.status
    error.reason = payload && payload.reason
    throw error
  }

  return payload
}

function pickMessages(messages, limit) {
  if (!limit || messages.length <= limit) {
    return messages
  }

  return messages.slice(-limit)
}

function redactContactFields(value) {
  if (Array.isArray(value)) {
    return value.map(redactContactFields)
  }

  if (!value || typeof value !== 'object') {
    return value
  }

  return Object.entries(value).reduce((result, [key, item]) => {
    if (['email', 'phone', 'phone_number'].includes(key.toLowerCase())) {
      return result
    }

    result[key] = redactContactFields(item)
    return result
  }, {})
}

function formatTimestamp(value) {
  if (!value) {
    return 'unknown-time'
  }

  return new Date(value).toISOString()
}

function compactText(value, maxLength = 220) {
  if (value == null) {
    return ''
  }

  const text = String(value).replace(/\s+/g, ' ').trim()

  if (text.length <= maxLength) {
    return text
  }

  return `${text.slice(0, maxLength - 3)}...`
}

function formatValue(value) {
  if (value == null) {
    return 'unknown'
  }

  if (typeof value === 'object') {
    return compactText(JSON.stringify(value))
  }

  return compactText(value)
}

function messageBody(message) {
  if (typeof message.content === 'string') {
    return compactText(message.content)
  }

  if (
    message.content &&
    typeof message.content === 'object' &&
    typeof message.content.text === 'string'
  ) {
    return compactText(message.content.text)
  }

  if (typeof message.preview === 'string' && message.preview.trim()) {
    return compactText(message.preview)
  }

  if (message.content && typeof message.content === 'object') {
    return compactText(JSON.stringify(message.content))
  }

  return ''
}

function messageAuthor(message, includeContact) {
  if (message.from === 'operator') {
    return compactText(
      (message.user &&
        (message.user.nickname || (includeContact && message.user.email))) ||
        'operator'
    )
  }

  if (message.from === 'user') {
    return compactText(
      (message.user &&
        (message.user.nickname || (includeContact && message.user.email))) ||
        'user'
    )
  }

  return compactText(message.from || 'unknown')
}

function formatSummary(target, payload, options) {
  const displayedMessages = pickMessages(payload.messages, options.limit)
  const conversation = payload.conversation
  const meta = payload.meta || {}
  const participants = Array.isArray(conversation.participants)
    ? conversation.participants.length
    : 0

  const lines = [
    `Website: ${payload.website?.name || 'unknown'} (${payload.website?.domain || 'unknown'})`,
    `Website ID: ${target.websiteId}`,
    `Session ID: ${target.sessionId}`,
    `State: ${formatValue(conversation.state)}`,
    `Status: ${formatValue(conversation.status)}`,
    `Active: ${formatValue(conversation.active)}`,
    `Unread: ${formatValue(conversation.unread)}`,
    `Participants: ${participants}`,
    `Visitor: ${compactText(meta.nickname || 'unknown')}`,
  ]

  if (options.includeContact && meta.email) {
    lines.push(`Visitor email: ${meta.email}`)
  }

  if (options.includeContact && meta.phone) {
    lines.push(`Visitor phone: ${meta.phone}`)
  }

  lines.push(
    `Messages: ${payload.messageTotal} total${options.limit ? `, showing last ${displayedMessages.length}` : ''}`
  )
  lines.push('')

  for (const message of displayedMessages) {
    lines.push(
      `[${formatTimestamp(message.timestamp)}] ${messageAuthor(message, options.includeContact)} (${message.from || 'unknown'}/${message.type || 'unknown'}): ${messageBody(message)}`
    )
  }

  return lines.join('\n')
}

async function selectSession(sessions, websiteId, request = fetchJson) {
  for (const session of sessions) {
    const headers = {
      Accept: 'application/json',
      Authorization: `Basic ${Buffer.from(`${session.identifier}:${session.key}`).toString('base64')}`,
      'X-Crisp-Tier': 'user',
    }
    try {
      if (websiteId) {
        const websitePayload = await request(
          `https://api.crisp.chat/v1/website/${websiteId}`, headers
        )
        return { headers, websiteId, websitePayload }
      }
      const websitesPayload = await request(
        'https://api.crisp.chat/v1/user/account/websites', headers
      )
      const list = (websitesPayload && websitesPayload.data) || []
      if (!list.length) throw new Error('No Crisp websites found for the saved desktop session')
      const chosen = list[0]
      return { headers, websiteId: chosen.id || chosen.website_id, websitePayload: { data: chosen } }
    } catch (error) {
      // Permission errors, rate limits and network failures must not trigger retries.
      if (error.status !== 401 || error.reason !== 'invalid_session') throw error
    }
  }
  throw new Error('No valid saved Crisp desktop session found; the app may still be signed in')
}

async function listConversations(websiteId, headers, options, request = fetchJson) {
  const conversations = []
  const query = options.resolved ? '?filter_resolved=1' : ''
  for (let page = 1; page <= options.pages; page += 1) {
    const payload = await request(
      `https://api.crisp.chat/v1/website/${websiteId}/conversations/${page}${query}`,
      headers
    )
    const items = (payload && payload.data) || []
    if (!items.length) break
    conversations.push(...items)
  }
  return conversations
}

function formatConversationList(website, websiteId, conversations, options) {
  const lines = [
    `Website: ${(website && website.name) || 'unknown'} (${(website && website.domain) || 'unknown'})`,
    `Website ID: ${websiteId}`,
    `Conversations: ${conversations.length}`,
    '',
  ]
  for (const item of conversations) {
    const updated = formatTimestamp(item.updated_at || item.created_at)
    const state = formatValue(item.state)
    const preview = compactText(item.last_message || '', 180)
    const nick = options.includeContact && item.meta && item.meta.email
      ? `${compactText(item.meta.nickname || 'unknown')} <${item.meta.email}>`
      : compactText((item.meta && item.meta.nickname) || 'unknown')
    lines.push(`[${updated}] ${item.session_id} (${state}) ${nick}: ${preview}`)
  }
  return lines.join('\n')
}

async function main() {
  const { options, positional } = parseArgs(process.argv.slice(2))

  if (options.list) {
    const { headers, websiteId, websitePayload } = await selectSession(
      extractSessions(LEVELDB_DIR), options.websiteId
    )
    let conversations = await listConversations(websiteId, headers, options)
    if (!options.includeContact) {
      conversations = redactContactFields(conversations)
    }
    if (options.json) {
      console.log(JSON.stringify({ website: websitePayload && websitePayload.data, websiteId, conversations }, null, 2))
      return
    }
    console.log(formatConversationList(websitePayload && websitePayload.data, websiteId, conversations, options))
    return
  }

  const target = parseTarget(positional)

  if (options.dryRun) {
    console.log(
      JSON.stringify(
        {
          ...target,
          includeContact: options.includeContact,
          json: options.json,
          limit: options.limit,
        },
        null,
        2
      )
    )
    return
  }

  const { headers, websitePayload } = await selectSession(
    extractSessions(LEVELDB_DIR), target.websiteId
  )
  const base = `https://api.crisp.chat/v1/website/${target.websiteId}/conversation/${target.sessionId}`

  const [conversationPayload, metaPayload, messagesPayload] = await Promise.all([
    fetchJson(base, headers),
    fetchJson(`${base}/meta`, headers),
    fetchJson(`${base}/messages`, headers),
  ])

  const allMessages = (messagesPayload && messagesPayload.data) || []
  let payload = {
    website: websitePayload && websitePayload.data,
    conversation: conversationPayload && conversationPayload.data,
    meta: metaPayload && metaPayload.data,
    messageTotal: allMessages.length,
    messages: pickMessages(allMessages, options.limit),
  }

  if (!options.includeContact) {
    payload = redactContactFields(payload)
  }

  if (options.json) {
    console.log(JSON.stringify(payload, null, 2))
    return
  }

  console.log(formatSummary(target, payload, options))
}

if (require.main === module) {
  main().catch((error) => {
    fail(error.message || String(error))
  })
}

module.exports = { extractSessions, selectSession, listConversations, parseArgs, fetchJson }
