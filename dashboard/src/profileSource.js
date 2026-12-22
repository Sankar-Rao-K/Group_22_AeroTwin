// Where the rod temperature profile comes from (Day 11).
// First choice: Babur's API (GET /reference/rod/profile?t=...), which can give any time from 0 to 10 s.
// If the API isn't running or answers badly, fall back to the static file public/data/profile_10s.csv (10 s only).
import { parseProfileCsv } from './colormap.js'

export const API_URL = (import.meta.env?.VITE_API_URL ?? 'http://127.0.0.1:8000').replace(/\/$/, '')
export const FALLBACK_FILE = '/data/profile_10s.csv'

// Turns the API's {x_m: [...], temperature_K: [...], time_s} into the dashboard's profile rows.
export function profileFromApi(json) {
  const xs = json?.x_m
  const ts = json?.temperature_K
  if (!Array.isArray(xs) || !Array.isArray(ts) || xs.length < 2 || xs.length !== ts.length) {
    throw new Error('API profile must have x_m and temperature_K arrays of the same length')
  }
  const rows = xs.map((x, i) => ({ x_m: Number(x), temperature_K: Number(ts[i]) }))
  if (!rows.every((r) => Number.isFinite(r.x_m) && Number.isFinite(r.temperature_K))) {
    throw new Error('API profile has a non-numeric value')
  }
  return { time_s: Number(json.time_s), profile: rows.sort((a, b) => a.x_m - b.x_m) }
}

// Day 12: shared with plateSource.js. Gives up after timeoutMs, or when the caller cancels.
export async function fetchJsonWithTimeout(url, { fetchImpl = fetch, timeoutMs = 1500, signal } = {}) {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), timeoutMs)
  const abort = () => controller.abort()
  signal?.addEventListener('abort', abort)
  try {
    const r = await fetchImpl(url, { signal: controller.signal })
    if (!r.ok) throw new Error(`API answered ${r.status}`)
    return await r.json()
  } finally {
    clearTimeout(timer)
    signal?.removeEventListener('abort', abort)
  }
}

async function fromApi(time, fetchImpl, apiUrl, timeoutMs, signal) {
  const json = await fetchJsonWithTimeout(`${apiUrl}/reference/rod/profile?t=${encodeURIComponent(time)}`, { fetchImpl, timeoutMs, signal })
  return profileFromApi(json)
}

// Returns { source: 'api' | 'file' | 'none', time_s, profile, error? }. Never throws.
export async function loadProfile({ time = 10, fetchImpl = fetch, apiUrl = API_URL, timeoutMs = 1500, signal } = {}) {
  let apiError
  try {
    return { source: 'api', ...(await fromApi(time, fetchImpl, apiUrl, timeoutMs, signal)) }
  } catch (e) {
    apiError = e
  }
  if (signal?.aborted) return { source: 'none', time_s: time, profile: [], error: 'cancelled' }
  try {
    const r = await fetchImpl(FALLBACK_FILE)
    if (!r.ok) throw new Error(`file answered ${r.status}`)
    return { source: 'file', time_s: 10, profile: parseProfileCsv(await r.text()), error: String(apiError?.message ?? apiError) }
  } catch (e) {
    return { source: 'none', time_s: time, profile: [], error: String(e?.message ?? e) }
  }
}
