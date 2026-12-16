import { MAX_TEMP, MIN_TEMP } from './colormap.js'

export default function Legend({ metadata }) {
  return (
    <aside className="temperature-legend" aria-label="Temperature legend">
      <strong>Demo colouring, not a blade simulation</strong>
      <span>1D rod profile mapped across blade chord</span>
      <div className="legend-bar" />
      <div className="legend-ticks"><span>{MIN_TEMP} K</span><span>550 K</span><span>{MAX_TEMP} K</span></div>
      <small>10 s profile · fixture_mode={String(metadata?.fixture_mode ?? 'unknown')}</small>
      {metadata?.alpha_m2_s && <small>α = {Number(metadata.alpha_m2_s).toExponential(3)} m²/s</small>}
    </aside>
  )
}
