export const MIN_TEMP = 300
export const MAX_TEMP = 800

const STOPS = [
  [0.0, '#000004'], [0.12, '#1b0c41'], [0.25, '#4a0c6b'],
  [0.38, '#781c6d'], [0.5, '#a52c60'], [0.62, '#cf4446'],
  [0.75, '#ed6925'], [0.87, '#fb9b06'], [1.0, '#fcffa4'],
]

function hexRgb(hex) {
  return [1, 3, 5].map((i) => Number.parseInt(hex.slice(i, i + 2), 16))
}
function rgbHex(rgb) {
  return `#${rgb.map((v) => Math.round(v).toString(16).padStart(2, '0')).join('')}`
}

export function temperatureToColor(temp) {
  const value = Math.max(MIN_TEMP, Math.min(MAX_TEMP, Number(temp)))
  const t = (value - MIN_TEMP) / (MAX_TEMP - MIN_TEMP)
  let upper = STOPS.findIndex(([position]) => position >= t)
  if (upper <= 0) return STOPS[0][1]
  if (upper < 0) return STOPS.at(-1)[1]
  const [loT, loHex] = STOPS[upper - 1]
  const [hiT, hiHex] = STOPS[upper]
  const f = (t - loT) / (hiT - loT)
  const lo = hexRgb(loHex)
  const hi = hexRgb(hiHex)
  return rgbHex(lo.map((v, i) => v + f * (hi[i] - v)))
}

export function parseProfileCsv(csv) {
  const lines = csv.trim().split(/\r?\n/)
  if (lines.length < 2 || lines[0].trim() !== 'x_m,temperature_K') {
    throw new Error('Expected CSV columns: x_m,temperature_K')
  }
  return lines.slice(1).filter(Boolean).map((line) => {
    const [x, temperature] = line.split(',').map(Number)
    if (!Number.isFinite(x) || !Number.isFinite(temperature)) throw new Error('Invalid profile row')
    return { x_m: x, temperature_K: temperature }
  }).sort((a, b) => a.x_m - b.x_m)
}

export function temperatureAtChord(profile, fraction) {
  if (!profile?.length) return 300
  const x = profile[0].x_m + Math.max(0, Math.min(1, fraction)) * (profile.at(-1).x_m - profile[0].x_m)
  if (x <= profile[0].x_m) return profile[0].temperature_K
  if (x >= profile.at(-1).x_m) return profile.at(-1).temperature_K
  const hi = profile.findIndex((point) => point.x_m >= x)
  const a = profile[hi - 1]
  const b = profile[hi]
  const f = (x - a.x_m) / (b.x_m - a.x_m)
  return a.temperature_K + f * (b.temperature_K - a.temperature_K)
}
