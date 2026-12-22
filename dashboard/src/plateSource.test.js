import assert from 'node:assert/strict'
import test from 'node:test'
import { fieldPixels, heatedBand, loadPlate, nodeAt, plateFromApi } from './plateSource.js'

// 3 x-nodes, 2 y-nodes: hot on the left, cold on the right
const apiBody = {
  time_s: 2, case: 'plate_partial_2d', grid_policy: 'legacy', reference_status: 'legacy_compatibility',
  x_m: [0, 0.05, 0.1], y_m: [0, 0.05], array_order: ['y', 'x'], shape: [2, 3],
  temperature_K: [[800, 400, 300], [700, 350, 300]],
}
const fileBody = { ...apiBody, time_s: 10, meta: { note: 'static 10 s field' } }

function fakeFetch({ api = 'ok', file = 'ok' } = {}) {
  const calls = []
  const impl = (url, opts = {}) => {
    calls.push(url)
    if (url.includes('/reference/plate/field')) {
      if (api === 'down') return Promise.reject(new TypeError('Failed to fetch'))
      if (api === 'slow') return new Promise((_, reject) => opts.signal.addEventListener('abort', () => reject(new Error('aborted'))))
      if (api === 'bad') return Promise.resolve({ ok: true, json: async () => ({ ...apiBody, temperature_K: [[800, 400]] }) })
      return Promise.resolve({ ok: true, json: async () => apiBody })
    }
    if (file === 'missing') return Promise.resolve({ ok: false, status: 404 })
    return Promise.resolve({ ok: true, json: async () => fileBody })
  }
  return { impl, calls }
}

test('asks the API for the chosen time, case and grid', async () => {
  const { impl, calls } = fakeFetch()
  const r = await loadPlate({ time: 2, kase: 'partial', resolution: 'aligned', fetchImpl: impl, apiUrl: 'http://api' })
  assert.equal(r.source, 'api')
  assert.equal(r.field.time_s, 2)
  assert.deepEqual(calls, ['http://api/reference/plate/field?t=2&case=partial&resolution=aligned'])
})

test('the aligned grid is only asked for with partial heating', async () => {
  const { impl, calls } = fakeFetch()
  await loadPlate({ kase: 'default', resolution: 'aligned', fetchImpl: impl, apiUrl: 'http://api' })
  assert.match(calls[0], /case=default&resolution=legacy$/)
})

for (const api of ['down', 'bad', 'slow']) {
  test(`falls back to the 10 s file when the API is ${api}`, async () => {
    const r = await loadPlate({ time: 3, fetchImpl: fakeFetch({ api }).impl, apiUrl: 'http://api', timeoutMs: 20 })
    assert.equal(r.source, 'file')
    assert.equal(r.field.time_s, 10)
    assert.equal(r.meta.note, 'static 10 s field')
    assert.ok(r.error)
  })
}

test('API and file both missing gives no field and no crash', async () => {
  const r = await loadPlate({ fetchImpl: fakeFetch({ api: 'down', file: 'missing' }).impl, apiUrl: 'http://api' })
  assert.equal(r.source, 'none')
  assert.equal(r.field, null)
})

test('reads [y][x] rows into one flat array, with min and max', () => {
  const f = plateFromApi(apiBody)
  assert.equal(f.nx, 3)
  assert.equal(f.ny, 2)
  assert.deepEqual(Array.from(f.values), [800, 400, 300, 700, 350, 300])
  assert.equal(f.min, 300)
  assert.equal(f.max, 800)
})

test('rejects ragged rows, wrong order and non-numbers', () => {
  assert.throws(() => plateFromApi({ ...apiBody, temperature_K: [[800, 400, 300], [700]] }))
  assert.throws(() => plateFromApi({ ...apiBody, array_order: ['x', 'y'] }))
  assert.throws(() => plateFromApi({ ...apiBody, temperature_K: [[800, 'hot', 300], [700, 350, 300]] }))
})

test('pixels put the top of the plate (largest y) in the first row', () => {
  const px = fieldPixels(plateFromApi(apiBody))
  assert.equal(px.length, 3 * 2 * 4)
  // first pixel = x 0, y 0.05 -> 700 K; first pixel of row 2 = x 0, y 0 -> 800 K (brighter)
  const top = px[0] + px[1] + px[2]
  const bottom = px[12] + px[13] + px[14]
  assert.ok(bottom > top)
  assert.equal(px[3], 255)
})

test('hover readout picks the nearest node', () => {
  const f = plateFromApi(apiBody)
  assert.deepEqual(nodeAt(f, 0, 1), { x_m: 0, y_m: 0.05, temperature_K: 700 })
  assert.deepEqual(nodeAt(f, 0.9, 0.1), { x_m: 0.1, y_m: 0, temperature_K: 300 })
  assert.equal(nodeAt(f, -1, 2).temperature_K, 700) // clamped to the plate
})

test('heated band comes from the config, or the whole edge for full heating', () => {
  const config = { boundaries: { plate_partial: { heated_y_min_m: 0.015, heated_y_max_m: 0.035 } } }
  assert.deepEqual(heatedBand('partial', config), [0.015, 0.035])
  assert.deepEqual(heatedBand('default', config), [0, 0.05])
  assert.equal(heatedBand('partial', null), null)
})
