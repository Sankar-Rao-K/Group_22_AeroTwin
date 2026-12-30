// Day 20: is Babur's API answering? Shown in the header on every page.
import { API_URL, fetchJsonWithTimeout } from './profileSource.js'

export const STATUS = {
  checking: { label: 'Checking API…', tone: 'muted' },
  live: { label: 'API live', tone: 'good' },
  offline: { label: 'Static data (API offline)', tone: 'warn' },
}

// One check of GET /health. Resolves to 'live' only for a JSON answer with status "ok"; anything else is 'offline'.
export async function checkHealth({ fetchImpl = fetch, timeoutMs = 1500, signal } = {}) {
  try {
    const json = await fetchJsonWithTimeout(`${API_URL}/health`, { fetchImpl, timeoutMs, signal })
    return json?.status === 'ok' ? 'live' : 'offline'
  } catch {
    return 'offline'
  }
}
