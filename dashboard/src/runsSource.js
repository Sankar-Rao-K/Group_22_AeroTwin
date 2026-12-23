// Stored PINN training runs, from Babur's API (Day 13).
// GET /runs/pinn lists runs newest first. With Babur's Day 13 API each item carries a "summary"; without it,
// the loader fetches each run (up to MAX_DETAILS) and pulls the same numbers out itself.
// Every stored run is an unverified submission; smoke runs are code checks, not results.
import { API_URL, fetchJsonWithTimeout } from './profileSource.js'

export const MAX_DETAILS = 10
export const METRICS = {
  rmse_K: 'RMSE (2 mm grid)',
  aligned_away_rmse_K: 'RMSE away from band ends (aligned grid)',
  max_abs_K: 'max error (2 mm grid)',
}

const num = (v) => (typeof v === 'number' && Number.isFinite(v) ? v : null)

// One flat row per run, whichever way the numbers arrived.
export function runRow(item, detail = null) {
  const s = item.summary ?? {}
  const m = detail?.metrics ?? {}
  const aligned = m.aligned && typeof m.aligned === 'object' ? m.aligned : {}
  const pick = (k) => num(s[k] ?? m[k])
  const status = s.status ?? m.status ?? null
  return {
    id: item.id, created_at: item.created_at ?? null, case: item.case ?? m.case ?? null,
    variant: s.variant ?? m.variant ?? null, status, smoke: status === 'smoke',
    seed: pick('seed'), adam_steps: pick('adam_steps'),
    rmse_K: pick('rmse_K'), mae_K: pick('mae_K'), max_abs_K: pick('max_abs_K'), warmed_rmse_K: pick('warmed_rmse_K'),
    aligned_away_rmse_K: num(s.aligned_away_rmse_K ?? aligned.away_rmse_K),
    aligned_near_max_abs_K: num(s.aligned_near_max_abs_K ?? aligned.near_max_abs_K),
  }
}

// Returns { source: 'api' | 'none', runs, error? }. Never throws.
export async function loadRuns({ fetchImpl = fetch, apiUrl = API_URL, timeoutMs = 1500, limit = 20, kase = null, signal } = {}) {
  const opts = { fetchImpl, timeoutMs, signal }
  try {
    const q = `limit=${limit}${kase ? `&case=${encodeURIComponent(kase)}` : ''}`
    const list = await fetchJsonWithTimeout(`${apiUrl}/runs/pinn?${q}`, opts)
    if (!Array.isArray(list?.runs)) throw new Error('API answer has no runs list')
    const runs = []
    for (const [i, item] of list.runs.entries()) {
      if (item.summary || i >= MAX_DETAILS) runs.push(runRow(item))
      else runs.push(runRow(item, await fetchJsonWithTimeout(`${apiUrl}/runs/pinn/${item.id}`, opts)))
    }
    return { source: 'api', runs }
  } catch (e) {
    return { source: 'none', runs: [], error: String(e?.message ?? e) }
  }
}

// Smallest error first; runs without that number go last. Smoke runs never come before real ones.
export function sortRuns(runs, key = 'rmse_K') {
  return [...runs].sort((a, b) => (a.smoke - b.smoke) || ((a[key] ?? Infinity) - (b[key] ?? Infinity)) || (b.id - a.id))
}

// Bar length 0–1 against the largest value shown, for the little bar chart.
export function barFraction(value, runs, key) {
  const max = Math.max(0, ...runs.map((r) => r[key] ?? 0))
  return value == null || max <= 0 ? 0 : value / max
}
