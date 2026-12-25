import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import test from 'node:test'
import { markerPosition, parseLayout, valueAt } from './sensors.js'

const file = JSON.parse(readFileSync(new URL('../public/data/sensor_layout.json', import.meta.url)))
const field = { x_m: [0, 0.002, 0.004], y_m: [0, 0.002], nx: 3, ny: 2, values: Float64Array.from([300, 310, 320, 400, 410, 420]) }

test('the exported layout parses into metres', () => {
  const layout = parseLayout(file)
  assert.equal(layout.sensors.length, 6)
  assert.deepEqual(layout.sensors.map((s) => s.id), ['S1', 'S2', 'S3', 'S4', 'S5', 'S6'])
  assert.equal(layout.sensors[0].x_m, 0.002)
  assert.equal(layout.sensors[0].y_m, 0.025)
  assert.equal(layout.noise_std_K, 1)
  assert.equal(layout.source, 'config/sensor_layout.json')
})

test('bad layouts are refused', () => {
  assert.throws(() => parseLayout({ sensors: [] }))
  assert.throws(() => parseLayout({ sensors: [{ id: 'A', x_mm: 1, y_mm: 1 }, { id: 'A', x_mm: 2, y_mm: 2 }] }))
  assert.throws(() => parseLayout({ sensors: [{ id: 'A', x_mm: 'x', y_mm: 1 }] }))
  assert.throws(() => parseLayout(null))
})

test('marker positions are percentages of the plate', () => {
  assert.deepEqual(markerPosition({ x_m: 0.005, y_m: 0.025 }, 0.1, 0.05), { left: 5, bottom: 50 })
  assert.equal(markerPosition({ x_m: 0.2, y_m: 0.025 }, 0.1, 0.05), null)
  assert.equal(markerPosition({ x_m: 0.01, y_m: 0.01 }, 0, 0.05), null)
})

test('values are exact at nodes and bilinear between them', () => {
  assert.equal(valueAt(field, { x_m: 0.002, y_m: 0 }), 310)
  assert.equal(valueAt(field, { x_m: 0.004, y_m: 0.002 }), 420)
  assert.ok(Math.abs(valueAt(field, { x_m: 0.001, y_m: 0.001 }) - 355) < 1e-9)
  assert.ok(Math.abs(valueAt(field, { x_m: 0.003, y_m: 0.0005 }) - 340) < 1e-9)
})

test('values outside the field are null', () => {
  assert.equal(valueAt(field, { x_m: 0.005, y_m: 0.001 }), null)
  assert.equal(valueAt(field, { x_m: 0.001, y_m: -0.001 }), null)
})
