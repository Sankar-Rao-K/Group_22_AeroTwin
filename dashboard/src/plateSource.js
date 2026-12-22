// Where the 2D plate temperature map comes from (Day 12).
// First choice: Babur's API, GET /reference/plate/field?t=...&case=partial|default&resolution=legacy|aligned.
// If the API isn't running, fall back to public/data/plate_partial_10s.json: partial heating, 2 mm grid, 10 s only.
// The values are his finite-difference reference, not a PINN result.
import { temperatureToColor } from './colormap.js'
import { API_URL, fetchJsonWithTimeout } from './profileSource.js'

export const PLATE_FALLBACK_FILE = '/data/plate_partial_10s.json'
export const CASES = ['partial', 'default']
export const RESOLUTIONS = ['legacy', 'aligned']

// The API's {x_m, y_m, temperature_K: [y][x]} turned into one flat row-major array (row = y, column = x).
export function plateFromApi(json) {
  const xs = json?.x_m
  const ys = json?.y_m
  const rows = json?.temperature_K
  if (!Array.isArray(xs) || !Array.isArray(ys) || !Array.isArray(rows) || xs.length < 2 || ys.length < 2) {
    throw new Error('Plate field must have x_m, y_m and temperature_K arrays')
  }
  if (json.array_order && json.array_order.join(',') !== 'y,x') throw new Error(`Unexpected array order ${json.array_order}`)
  if (rows.length !== ys.length || rows.some((row) => !Array.isArray(row) || row.length !== xs.length)) {
    throw new Error(`temperature_K must be ${ys.length} rows of ${xs.length} values`)
  }
  const nx = xs.length
  const ny = ys.length
  const values = new Float64Array(nx * ny)
  let min = Infinity
  let max = -Infinity
  rows.forEach((row, j) => row.forEach((v, i) => {
    const t = Number(v)
    if (!Number.isFinite(t)) throw new Error('Plate field has a non-numeric value')
    values[j * nx + i] = t
    min = Math.min(min, t)
    max = Math.max(max, t)
  }))
  return {
    time_s: Number(json.time_s), case: json.case ?? null, resolution: json.grid_policy ?? null,
    status: json.reference_status ?? null, x_m: xs.map(Number), y_m: ys.map(Number), nx, ny, values, min, max,
  }
}

// Returns { source: 'api' | 'file' | 'none', field, error? }. Never throws.
// The file only holds partial heating on the 2 mm grid at 10 s, so that is what the fallback always shows.
export async function loadPlate({ time = 10, kase = 'partial', resolution = 'legacy', fetchImpl = fetch, apiUrl = API_URL, timeoutMs = 1500, signal } = {}) {
  if (!CASES.includes(kase)) throw new Error(`case must be one of ${CASES}`)
  if (!RESOLUTIONS.includes(resolution)) throw new Error(`resolution must be one of ${RESOLUTIONS}`)
  if (kase === 'default' && resolution === 'aligned') resolution = 'legacy' // the aligned grid exists only for partial heating
  let apiError
  try {
    const q = `t=${encodeURIComponent(time)}&case=${kase}&resolution=${resolution}`
    const json = await fetchJsonWithTimeout(`${apiUrl}/reference/plate/field?${q}`, { fetchImpl, timeoutMs, signal })
    return { source: 'api', field: plateFromApi(json) }
  } catch (e) {
    apiError = e
  }
  if (signal?.aborted) return { source: 'none', field: null, error: 'cancelled' }
  try {
    const r = await fetchImpl(PLATE_FALLBACK_FILE)
    if (!r.ok) throw new Error(`file answered ${r.status}`)
    const json = await r.json()
    return { source: 'file', field: plateFromApi(json), meta: json.meta ?? null, error: String(apiError?.message ?? apiError) }
  } catch (e) {
    return { source: 'none', field: null, error: String(e?.message ?? e) }
  }
}

// Heated part of the left edge, in metres: the configured band for partial heating, the whole edge otherwise.
export function heatedBand(kase, config, width = 0.05) {
  if (kase === 'default') return [0, width]
  const p = config?.boundaries?.plate_partial
  const lo = Number(p?.heated_y_min_m)
  const hi = Number(p?.heated_y_max_m)
  return Number.isFinite(lo) && Number.isFinite(hi) && lo < hi ? [lo, hi] : null
}

function hexRgb(hex) {
  return [1, 3, 5].map((i) => Number.parseInt(hex.slice(i, i + 2), 16))
}

// RGBA pixels for a canvas, one pixel per grid node, with y = max at the top row so the plate isn't upside down.
export function fieldPixels(field) {
  const { nx, ny, values } = field
  const pixels = new Uint8ClampedArray(nx * ny * 4)
  for (let j = 0; j < ny; j += 1) {
    const row = ny - 1 - j
    for (let i = 0; i < nx; i += 1) {
      const [r, g, b] = hexRgb(temperatureToColor(values[j * nx + i]))
      const k = (row * nx + i) * 4
      pixels[k] = r
      pixels[k + 1] = g
      pixels[k + 2] = b
      pixels[k + 3] = 255
    }
  }
  return pixels
}

// Nearest grid node to a point given as fractions (0-1) across and up the plate. For the hover readout.
export function nodeAt(field, fx, fy) {
  const i = Math.round(Math.max(0, Math.min(1, fx)) * (field.nx - 1))
  const j = Math.round(Math.max(0, Math.min(1, fy)) * (field.ny - 1))
  return { x_m: field.x_m[i], y_m: field.y_m[j], temperature_K: field.values[j * field.nx + i] }
}
