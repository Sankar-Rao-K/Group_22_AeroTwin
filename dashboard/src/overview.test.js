import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import test from 'node:test'
import { STATIC_SETUP, STATUS_ITEMS, alphaOf, diffusionLengthMm, setupFromConfig } from './overview.js'

const config = JSON.parse(readFileSync(new URL('../../config/material_config.json', import.meta.url)))

test('the static set-up matches config/material_config.json', () => {
  const live = setupFromConfig(config)
  for (const key of ['k', 'rho', 'cp', 'initial_K', 'hot_K', 'ramp_s', 'duration_s']) assert.equal(STATIC_SETUP[key], live[key], key)
  assert.deepEqual(live.plate_mm, STATIC_SETUP.plate_mm)
  assert.deepEqual(live.band_mm, STATIC_SETUP.band_mm)
})

test('alpha and the diffusion length', () => {
  assert.ok(Math.abs(alphaOf(STATIC_SETUP) - 3.1998652688e-6) < 1e-15)
  assert.ok(Math.abs(diffusionLengthMm(STATIC_SETUP) - 5.66) < 0.01)
})

test('a partial config gives null instead of wrong numbers', () => {
  assert.equal(setupFromConfig({}), null)
  assert.equal(alphaOf({ k: 1 }), null)
})

test('the status list says training has not been run', () => {
  assert.ok(STATUS_ITEMS.some((s) => !s.done && /not run yet/.test(s.text)))
})
