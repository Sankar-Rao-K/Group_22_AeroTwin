import { useEffect, useRef, useState } from 'react'
import { MAX_TEMP, MIN_TEMP } from './colormap.js'
import { fieldPixels, nodeAt } from './plateSource.js'
import { markerPosition, valueAt } from './sensors.js'

const SOURCE_TEXT = { api: 'live from the API', file: 'static file (API not running)', none: 'no field found', loading: 'loading…' }
const mm = (m) => (m * 1000).toFixed(m * 1000 < 10 ? 1 : 0)

// Day 12: Babur's finite-difference plate field as a flat heatmap. One canvas pixel per grid node, scaled up by CSS.
// Day 15: mock sensor markers (Ritika's layout) over the field, with the reference value at each one.
export default function PlateHeatmap({ state, band, kase, setKase, resolution, setResolution, layout, showSensors, setShowSensors }) {
  const canvas = useRef(null)
  const [hover, setHover] = useState(null)
  const { source, field } = state
  const live = source === 'api'
  useEffect(() => {
    if (!field || !canvas.current) return
    canvas.current.width = field.nx
    canvas.current.height = field.ny
    canvas.current.getContext('2d').putImageData(new ImageData(fieldPixels(field), field.nx, field.ny), 0, 0)
  }, [field])
  const onMove = (e) => {
    if (!field) return
    const box = e.currentTarget.getBoundingClientRect()
    setHover(nodeAt(field, (e.clientX - box.left) / box.width, 1 - (e.clientY - box.top) / box.height))
  }
  const width = field ? field.y_m.at(-1) : 0.05
  const length = field ? field.x_m.at(-1) : 0.1
  const sensors = layout && showSensors ? layout.sensors : []
  const grid = field ? `${field.nx} × ${field.ny} nodes, ${mm(field.x_m[1] - field.x_m[0])} mm spacing` : ''
  return <div className="plate-panel">
    <div className="plate-figure">
      <div className="plate-y-axis"><span>{mm(width)} mm</span><span>y</span><span>0</span></div>
      <div className="plate-frame" onMouseMove={onMove} onMouseLeave={() => setHover(null)}>
        <canvas ref={canvas} className="plate-canvas" aria-label="Plate temperature map" />
        {sensors.map((s) => {
          const at = markerPosition(s, length, width)
          return at && <div key={s.id} className="sensor-marker" style={{ left: `${at.left}%`, bottom: `${at.bottom}%` }} title={`${s.id}: ${mm(s.x_m)}, ${mm(s.y_m)} mm${s.role ? ` (${s.role})` : ''}`}><span>{s.id}</span></div>
        })}
        {band && <div className="plate-band" style={{ bottom: `${(band[0] / width) * 100}%`, height: `${((band[1] - band[0]) / width) * 100}%` }} title={`Heated ${mm(band[0])}–${mm(band[1])} mm`} />}
      </div>
      <div className="plate-x-axis"><span>0</span><span>x (heated edge on the left)</span><span>{field ? mm(field.x_m.at(-1)) : 100} mm</span></div>
    </div>
    <aside className="temperature-legend plate-legend" aria-label="Plate legend">
      <strong>Plate reference field (finite difference)</strong>
      <span>{kase === 'partial' ? 'Partial heating: band on the left edge' : 'Whole left edge heated'}{band && kase === 'partial' ? `, ${mm(band[0])}–${mm(band[1])} mm` : ''}</span>
      <div className="legend-bar" />
      <div className="legend-ticks"><span>{MIN_TEMP} K</span><span>550 K</span><span>{MAX_TEMP} K</span></div>
      {field && <small>t = {field.time_s.toFixed(1)} s · {SOURCE_TEXT[source] ?? source}</small>}
      {!field && <small>{SOURCE_TEXT[source] ?? source}</small>}
      {field && <small>{grid} · {Math.round(field.min)}–{Math.round(field.max)} K</small>}
      {field?.status === 'aligned_candidate_review_required' && <small className="plate-warning">Aligned grid (band ends on nodes): candidate reference, still under review</small>}
      <small className="plate-readout">{hover ? `x = ${mm(hover.x_m)} mm, y = ${mm(hover.y_m)} mm: ${hover.temperature_K.toFixed(1)} K` : 'Hover over the plate to read a value'}</small>
      {layout && <div className="sensor-list">
        <label><input type="checkbox" checked={showSensors} onChange={(e) => setShowSensors(e.target.checked)} /> Mock sensors ({layout.sensors.length})</label>
        {showSensors && field && kase === 'partial' && layout.sensors.map((s) => {
          const v = valueAt(field, s)
          return <small key={s.id}>{s.id} ({mm(s.x_m)}, {mm(s.y_m)} mm): {v === null ? 'outside' : `${v.toFixed(1)} K`}</small>
        })}
        {showSensors && kase !== 'partial' && <small>The sensors are laid out for partial heating.</small>}
      </div>}
      <div className="plate-options" title={live ? '' : 'Start the API to change these'}>
        <button type="button" className={kase === 'partial' ? 'active' : ''} disabled={!live} onClick={() => setKase('partial')}>Partial</button>
        <button type="button" className={kase === 'default' ? 'active' : ''} disabled={!live} onClick={() => setKase('default')}>Full edge</button>
        <button type="button" className={resolution === 'legacy' ? 'active' : ''} disabled={!live} onClick={() => setResolution('legacy')}>2 mm</button>
        <button type="button" className={resolution === 'aligned' ? 'active' : ''} disabled={!live || kase !== 'partial'} onClick={() => setResolution('aligned')}>Aligned</button>
      </div>
    </aside>
  </div>
}
