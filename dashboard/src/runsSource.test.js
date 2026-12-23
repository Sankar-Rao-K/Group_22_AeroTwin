import assert from 'node:assert/strict'
import test from 'node:test'
import { barFraction, loadRuns, runRow, sortRuns } from './runsSource.js'

const withSummary = { runs: [
  { id: 3, created_at: '2026-12-23T16:00:00Z', case: 'plate_partial_2d', summary: { variant: 'depth', status: 'smoke', rmse_K: 183.7, max_abs_K: 500, seed: 2026, adam_steps: 30, aligned_away_rmse_K: 120.0 } },
  { id: 2, created_at: '2026-12-23T15:00:00Z', case: 'plate_partial_2d', summary: { variant: 'band', status: 'training run; review before reporting', rmse_K: 2.1, max_abs_K: 90, seed: 2026, adam_steps: 6000, aligned_away_rmse_K: 1.4 } },
] }
const detail = { id: 1, case: 'plate_partial_2d', metrics: { variant: 'deepxde', status: 'smoke', rmse_K: 194.9, max_abs_K: 551.2, seed: 2026, adam_steps: 30, aligned: { away_rmse_K: 130.0, near_max_abs_K: 460 } } }

function fake({ api = 'ok', body = withSummary } = {}) {
  const calls = []
  const impl = (url, opts = {}) => {
    calls.push(url)
    if (api === 'down') return Promise.reject(new TypeError('Failed to fetch'))
    if (api === 'slow') return new Promise((_, reject) => opts.signal.addEventListener('abort', () => reject(new Error('aborted'))))
    if (url.includes('/runs/pinn/')) return Promise.resolve({ ok: true, json: async () => detail })
    return Promise.resolve({ ok: true, json: async () => body })
  }
  return { impl, calls }
}

test('uses the summary in the list, with no extra requests', async () => {
  const { impl, calls } = fake()
  const r = await loadRuns({ fetchImpl: impl, apiUrl: 'http://api' })
  assert.equal(r.source, 'api')
  assert.deepEqual(calls, ['http://api/runs/pinn?limit=20'])
  assert.equal(r.runs[1].variant, 'band')
  assert.equal(r.runs[0].smoke, true)
})

test('older API without summaries: fetches each run for its numbers', async () => {
  const { impl, calls } = fake({ body: { runs: [{ id: 1, created_at: 'x', case: 'plate_partial_2d' }] } })
  const r = await loadRuns({ fetchImpl: impl, apiUrl: 'http://api' })
  assert.deepEqual(calls, ['http://api/runs/pinn?limit=20', 'http://api/runs/pinn/1'])
  assert.equal(r.runs[0].variant, 'deepxde')
  assert.equal(r.runs[0].aligned_away_rmse_K, 130.0)
  assert.equal(r.runs[0].aligned_near_max_abs_K, 460)
})

test('asks for one case when given', async () => {
  const { impl, calls } = fake()
  await loadRuns({ fetchImpl: impl, apiUrl: 'http://api', kase: 'rod_1d', limit: 5 })
  assert.equal(calls[0], 'http://api/runs/pinn?limit=5&case=rod_1d')
})

for (const api of ['down', 'slow']) {
  test(`API ${api}: no runs, no crash`, async () => {
    const r = await loadRuns({ fetchImpl: fake({ api }).impl, apiUrl: 'http://api', timeoutMs: 20 })
    assert.equal(r.source, 'none')
    assert.deepEqual(r.runs, [])
    assert.ok(r.error)
  })
}

test('a malformed answer is reported, not shown', async () => {
  const r = await loadRuns({ fetchImpl: fake({ body: { oops: true } }).impl, apiUrl: 'http://api' })
  assert.equal(r.source, 'none')
  assert.match(r.error, /no runs list/)
})

test('missing or non-numeric values become null, not 0', () => {
  const row = runRow({ id: 9, case: 'rod_1d', summary: { rmse_K: 'n/a', variant: null } })
  assert.equal(row.rmse_K, null)
  assert.equal(row.variant, null)
  assert.equal(row.smoke, false)
})

test('sorting: real runs before smoke runs, then smallest error', () => {
  const rows = withSummary.runs.map((i) => runRow(i)).concat([runRow({ id: 5, case: 'plate_partial_2d', summary: { status: 'training run', rmse_K: 1.0 } })])
  assert.deepEqual(sortRuns(rows).map((r) => r.id), [5, 2, 3])
  assert.deepEqual(sortRuns(rows, 'aligned_away_rmse_K').map((r) => r.id), [2, 5, 3])
})

test('bar lengths are fractions of the largest shown value', () => {
  const rows = withSummary.runs.map((i) => runRow(i))
  assert.equal(barFraction(183.7, rows, 'rmse_K'), 1)
  assert.ok(Math.abs(barFraction(2.1, rows, 'rmse_K') - 2.1 / 183.7) < 1e-12)
  assert.equal(barFraction(null, rows, 'rmse_K'), 0)
})
