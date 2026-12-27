import test from 'node:test'
import assert from 'node:assert/strict'
import { MAX_TEMP, MIN_TEMP, parseProfileCsv, temperatureAtChord, temperatureToColor } from './colormap.js'

test('fixed colour scale uses expected inferno endpoints', () => {
  assert.equal(temperatureToColor(MIN_TEMP), '#000004')
  assert.equal(temperatureToColor(MAX_TEMP), '#fcffa4')
})
test('fixed scale clamps below and above range', () => {
  assert.equal(temperatureToColor(100), temperatureToColor(MIN_TEMP))
  assert.equal(temperatureToColor(1200), temperatureToColor(MAX_TEMP))
})
test('profile parser and linear interpolation work across chord', () => {
  const profile = parseProfileCsv('x_m,temperature_K\n0,800\n0.1,300')
  assert.equal(temperatureAtChord(profile, 0), 800)
  assert.equal(temperatureAtChord(profile, 0.5), 550)
  assert.equal(temperatureAtChord(profile, 1), 300)
})
test('profile parser rejects unexpected columns', () => {
  assert.throws(() => parseProfileCsv('x,temperature\n0,300'))
})
