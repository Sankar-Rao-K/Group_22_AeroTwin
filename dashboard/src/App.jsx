import { Suspense, useEffect, useMemo, useState } from 'react'
import { Bounds, OrbitControls } from '@react-three/drei'
import { Canvas } from '@react-three/fiber'
import BladeModel from './BladeModel.jsx'
import Legend from './Legend.jsx'
import PointsLayer from './PointsLayer.jsx'
import PlateHeatmap from './PlateHeatmap.jsx'
import PointsLegend from './PointsLegend.jsx'
import RunsPanel from './RunsPanel.jsx'
import { heatedBand, loadPlate } from './plateSource.js'
import { API_URL, loadProfile } from './profileSource.js'
import { parsePointSets } from './points.js'
import { SENSOR_LAYOUT_FILE, parseLayout } from './sensors.js'

const BLADE_FRAME_ROTATION = [-Math.PI / 2, 0, 0]

function useJson(url) {
  const [value, setValue] = useState(null)
  useEffect(() => { if (url) fetch(url).then((r) => r.ok ? r.json() : null).then(setValue).catch(() => setValue(null)) }, [url])
  return value
}
// Day 11: profile from Babur's API at any time 0-10 s, or the static 10 s file if the API isn't running
function useProfile(time) {
  const [state, setState] = useState({ source: 'loading', time_s: time, profile: [] })
  useEffect(() => {
    const controller = new AbortController()
    loadProfile({ time, signal: controller.signal }).then((r) => { if (!controller.signal.aborted) setState(r) })
    return () => controller.abort()
  }, [time])
  return state
}
// Day 12: plate field from Babur's API at any time, or the static 10 s file. Only loads while the plate view is open.
function usePlate(time, kase, resolution, enabled) {
  const [state, setState] = useState({ source: 'loading', field: null })
  useEffect(() => {
    if (!enabled) return undefined
    const controller = new AbortController()
    loadPlate({ time, kase, resolution, signal: controller.signal }).then((r) => { if (!controller.signal.aborted) setState(r) })
    return () => controller.abort()
  }, [time, kase, resolution, enabled])
  return state
}
function TimeSlider({ time, setTime, live }) {
  return <label className="time-slider" title={live ? '' : 'Start the API to move through time'}>
    <span>t = {time.toFixed(1)} s</span>
    <input type="range" min="0" max="10" step="0.5" value={time} disabled={!live} onChange={(e) => setTime(Number(e.target.value))} />
  </label>
}
// Day 10: training points exported by scripts/export_blade_points.py
function usePointSets() {
  const data = useJson('/data/blade_points.json')
  return useMemo(() => {
    if (!data) return null
    try { return { ...parsePointSets(data), meta: data.meta } } catch { return null }
  }, [data])
}
// Day 15: mock sensor layout exported by scripts/export_sensor_layout.py (Ritika's config). Only loads for the plate view.
function useSensorLayout(enabled) {
  const data = useJson(enabled ? SENSOR_LAYOUT_FILE : null)
  return useMemo(() => {
    if (!data) return null
    try { return parseLayout(data) } catch { return null }
  }, [data])
}
function ViewSwitch({ view, setView, hasPoints }) {
  return <div className="view-switch" role="group" aria-label="View">
    <button type="button" className={view === 'temperature' ? 'active' : ''} onClick={() => setView('temperature')}>Temperature demo</button>
    <button type="button" className={view === 'points' ? 'active' : ''} disabled={!hasPoints} onClick={() => setView('points')}>Training points</button>
    <button type="button" className={view === 'plate' ? 'active' : ''} onClick={() => setView('plate')}>Plate (2D)</button>
    <button type="button" className={view === 'runs' ? 'active' : ''} onClick={() => setView('runs')}>Runs</button>
  </div>
}
function GeometryLabel({ info }) {
  if (!info) return null
  return <div className="geometry-label"><strong>Week 1 geometry · simplified shape</strong><span>{info.profile}, chord {info.chord_mm} mm, span {info.span_mm} mm, max thickness {info.max_thickness_mm.toFixed(2)} mm</span><span>Sizes: {info.size_source}. Symmetric section, constant chord, no twist.</span><span>Mesh: {info.vertices} vertices, {info.faces} triangles, {info.watertight ? 'closed' : 'NOT closed'}</span></div>
}
export default function App() {
  const info = useJson('/models/blade.json')
  const metadata = useJson('/data/profile_metadata.json')
  const [time, setTime] = useState(10)
  const { profile, source, time_s: shownTime } = useProfile(time)
  const points = usePointSets()
  const [view, setView] = useState('temperature')
  const showPoints = view === 'points' && points
  const showPlate = view === 'plate'
  const showRuns = view === 'runs'
  const [kase, setKase] = useState('partial')
  const [resolution, setResolution] = useState('legacy')
  const plate = usePlate(time, kase, resolution, showPlate)
  const layout = useSensorLayout(showPlate)
  const [showSensors, setShowSensors] = useState(true)
  const apiConfig = useJson(showPlate ? `${API_URL}/reference/config` : null)
  const plateKase = plate.source === 'api' ? kase : 'partial' // the static file is always partial heating
  const band = heatedBand(plateKase, apiConfig?.config) ?? plate.meta?.heated_band_m ?? null
  const live = showPlate ? plate.source === 'api' : source === 'api'
  return <div className="app">
    <header className="header"><h1>AeroTwin</h1><p>Turbine blade heat · 3D viewer</p></header>
    <div className="viewer">
      <Canvas camera={{ position: [-45, 95, 85], fov: 40, near: 0.1, far: 2000 }} dpr={[1, 2]}>
        <color attach="background" args={['#d6dee9']} /><hemisphereLight args={['#ffffff', '#64748b', 0.9]} /><directionalLight position={[80, 120, 60]} intensity={1.2} /><directionalLight position={[-60, -40, -80]} intensity={0.4} />
        <Suspense fallback={null}><Bounds fit clip observe margin={1.4}><group rotation={BLADE_FRAME_ROTATION}><BladeModel profile={profile} ghost={Boolean(showPoints)} />{showPoints && <PointsLayer positions={points.positions} />}<axesHelper args={[30]} renderOrder={2} onUpdate={(axes) => { axes.material.depthTest = false }} /></group></Bounds></Suspense>
        <gridHelper args={[100, 10, '#94a3b8', '#b8c4d4']} /><OrbitControls makeDefault enableDamping />
      </Canvas>
      {showPlate ? <PlateHeatmap state={plate} band={band} kase={plateKase} setKase={setKase} resolution={plate.source === 'api' ? resolution : 'legacy'} setResolution={setResolution} layout={layout} showSensors={showSensors} setShowSensors={setShowSensors} /> : <GeometryLabel info={info} />}
      {!showPlate && (showPoints ? <PointsLegend counts={points.counts} meta={points.meta} /> : <Legend metadata={metadata} source={source} time={shownTime} />)}
      {showRuns && <RunsPanel />}
      {!showPoints && !showRuns && <TimeSlider time={time} setTime={setTime} live={live} />}
      <ViewSwitch view={view} setView={setView} hasPoints={Boolean(points)} />
    </div>
    <p className="footer">{showRuns ? <>Runs: PINN training results stored through Babur's API (<code>POST /runs/pinn</code>), newest first or sorted by error. The numbers are what the training script reported; the API labels every run an unverified submission. Smoke runs only show that the code works. Send runs with <code>python -m scripts.submit_runs</code>.</> : showPlate ? <>Plate: Babur’s finite-difference reference for the 0.1 × 0.05 m INCONEL plate (not a PINN result, not the blade). The orange mark shows the heated part of the left edge; the rest of the edges are insulated. “Aligned” is Babur’s finer grid that puts the band ends exactly on nodes; he still marks it as under review. The cyan dots are Ritika’s mock sensor positions for the Week 3 inverse test, with the reference value read off the field shown (synthetic, not measurements). Without the API, the static 10 s file is shown; rebuild it with <code>python -m scripts.export_plate_field</code>.</> : showPoints ? <>Training points: one seeded batch of the points where the blade PINN checks the heat equation (blue) and the boundary conditions (orange: heated strip, teal and purple: insulated). They are positions, not temperatures. Rebuild with <code>python -m scripts.export_blade_points</code>.</> : <>Colour is an illustrative mapping of Babur’s 1D rod profile across leading-edge-to-trailing-edge chord; it is not a 3D blade thermal solution. Source profile metadata is shown in the legend. Drag to rotate and scroll to zoom. Rebuild geometry with <code>python -m src.geometry.build_blade</code>.</>}</p>
  </div>
}
