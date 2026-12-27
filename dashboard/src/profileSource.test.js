import assert from 'node:assert/strict'
import test from 'node:test'
import { loadProfile, profileFromApi } from './profileSource.js'

const CSV = 'x_m,temperature_K\n0.0,800\n0.05,300\n0.1,300\n'
const apiBody = { time_s: 5, x_m: [0, 0.05, 0.1], temperature_K: [800, 310, 300] }

function fakeFetch({ api = 'ok', file = 'ok' } = {}) {
  const calls = []
  const impl = (url, opts = {}) => {
    calls.push(url)
    if (url.includes('/reference/rod/profile')) {
      if (api === 'down') return Promise.reject(new TypeError('Failed to fetch'))
      if (api === 'slow') return new Promise((_, reject) => opts.signal.addEventListener('abort', () => reject(new Error('aborted'))))
      if (api === 'bad') return Promise.resolve({ ok: true, json: async () => ({ x_m: [0, 1], temperature_K: [800] }) })
      if (api === '500') return Promise.resolve({ ok: false, status: 500 })
      return Promise.resolve({ ok: true, json: async () => apiBody })
    }
    if (file === 'missing') return Promise.resolve({ ok: false, status: 404 })
    return Promise.resolve({ ok: true, text: async () => CSV })
  }
  return { impl, calls }
}

test('uses the API when it answers, at the requested time', async () => {
  const { impl, calls } = fakeFetch()
  const r = await loadProfile({ time: 5, fetchImpl: impl, apiUrl: 'http://api' })
  assert.equal(r.source, 'api')
  assert.equal(r.time_s, 5)
  assert.deepEqual(r.profile[1], { x_m: 0.05, temperature_K: 310 })
  assert.deepEqual(calls, ['http://api/reference/rod/profile?t=5'])
})

for (const api of ['down', 'bad', '500']) {
  test(`falls back to the 10 s file when the API is ${api}`, async () => {
    const r = await loadProfile({ time: 3, fetchImpl: fakeFetch({ api }).impl, apiUrl: 'http://api' })
    assert.equal(r.source, 'file')
    assert.equal(r.time_s, 10)
    assert.equal(r.profile.length, 3)
    assert.ok(r.error)
  })
}

test('gives up on a slow API after the timeout', async () => {
  const start = Date.now()
  const r = await loadProfile({ fetchImpl: fakeFetch({ api: 'slow' }).impl, apiUrl: 'http://api', timeoutMs: 50 })
  assert.equal(r.source, 'file')
  assert.ok(Date.now() - start < 1000)
})

test('reports nothing rather than throwing when both are missing', async () => {
  const r = await loadProfile({ fetchImpl: fakeFetch({ api: 'down', file: 'missing' }).impl, apiUrl: 'http://api' })
  assert.equal(r.source, 'none')
  assert.deepEqual(r.profile, [])
})

test('profileFromApi checks the shape', () => {
  assert.throws(() => profileFromApi({ x_m: [0], temperature_K: [800] }), /same length/)
  assert.throws(() => profileFromApi({ x_m: [0, 1], temperature_K: [800, 'hot'] }), /non-numeric/)
  assert.equal(profileFromApi(apiBody).profile.length, 3)
})
