import { MAX_TEMP, MIN_TEMP } from './colormap.js'

const SOURCE_TEXT = { api: 'live from the API', file: 'static file (API not running)', none: 'no profile found', loading: 'loading…' }

export default function Legend({ metadata, source = 'file', time = 10 }) {
  return (
    <aside className="temperature-legend" aria-label="Temperature legend">
      <strong>Demo colouring, not a blade simulation</strong>
      <span>1D rod profile mapped across blade chord</span>
      <div className="legend-bar" />
      <div className="legend-ticks"><span>{MIN_TEMP} K</span><span>550 K</span><span>{MAX_TEMP} K</span></div>
      <small>Profile at t = {Number(time).toFixed(1)} s · {SOURCE_TEXT[source] ?? source}</small>
      {source !== 'api' && metadata && <small>File: {metadata.fixture_mode ? 'old test values' : 'INCONEL 718'}, α = {Number(metadata.alpha_m2_s).toExponential(3)} m²/s</small>}
    </aside>
  )
}
