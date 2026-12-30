import assert from 'node:assert/strict'
import test from 'node:test'
import { checkHealth, STATUS } from './apiStatus.js'

const answer = (body, ok = true) => async () => ({ ok, status: ok ? 200 : 500, json: async () => body })

test('a healthy API is live', async () => {
  assert.equal(await checkHealth({ fetchImpl: answer({ status: 'ok' }) }), 'live')
})

test('anything else is offline', async () => {
  assert.equal(await checkHealth({ fetchImpl: answer({ status: 'starting' }) }), 'offline')
  assert.equal(await checkHealth({ fetchImpl: answer({}, false) }), 'offline')
  assert.equal(await checkHealth({ fetchImpl: async () => { throw new TypeError('refused') } }), 'offline')
})

test('a slow API counts as offline', async () => {
  const slow = (_, { signal }) => new Promise((_, reject) => signal.addEventListener('abort', () => reject(new Error('aborted'))))
  assert.equal(await checkHealth({ fetchImpl: slow, timeoutMs: 20 }), 'offline')
})

test('every status has a label and a tone', () => {
  for (const s of Object.values(STATUS)) assert.ok(s.label && s.tone)
})
