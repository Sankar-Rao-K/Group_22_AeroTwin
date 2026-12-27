import assert from 'node:assert/strict'
import test from 'node:test'
import { POINT_SETS, boundsOf, parsePointSets } from './points.js'

const sample = {
  sets: {
    interior: [[1, 0, 2], [20, -1, 30]],
    heated_surface: [[0.5, 0.3, 10]],
    insulated_surface: [[30, 1.5, 60]],
    caps: [[10, 0, 0], [10, 0, 62.8]],
  },
}

test('every set is read into x, y, z triples', () => {
  const { positions, counts } = parsePointSets(sample)
  assert.deepEqual(counts, { interior: 2, heated_surface: 1, insulated_surface: 1, caps: 2 })
  assert.deepEqual(Array.from(positions.interior), [1, 0, 2, 20, -1, 30])
  assert.equal(POINT_SETS.length, Object.keys(positions).length)
})

test('missing sets and bad points are refused', () => {
  assert.throws(() => parsePointSets({}), /sets/)
  assert.throws(() => parsePointSets({ sets: { ...sample.sets, caps: undefined } }), /caps/)
  assert.throws(() => parsePointSets({ sets: { ...sample.sets, interior: [[1, 2]] } }), /Bad point 0/)
  assert.throws(() => parsePointSets({ sets: { ...sample.sets, interior: [[1, 2, Number.NaN]] } }), /Bad point/)
})

test('bounds cover all sets', () => {
  const { lo, hi } = boundsOf(parsePointSets(sample).positions)
  // stored as 32-bit floats, so compare to within 0.0001 mm
  const near = (a, b) => a.every((v, i) => Math.abs(v - b[i]) < 1e-4)
  assert.ok(near(lo, [0.5, -1, 0]), `lo = ${lo}`)
  assert.ok(near(hi, [30, 1.5, 62.8]), `hi = ${hi}`)
})
