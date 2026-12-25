import { Suspense, useEffect, useMemo, useState } from 'react'
import { Bounds, OrbitControls } from '@react-three/drei'
import { Canvas } from '@react-three/fiber'
import BladeModel from './BladeModel.jsx'
import Legend from './Legend.jsx'
import PointsLayer from './PointsLayer.jsx'
import PointsLegend from './PointsLegend.jsx'
import { loadProfile } from './profileSource.js'
import { parsePointSets } from './points.js'

const BLADE_FRAME_ROTATION = [-Math.PI / 2, 0, 0]

function useJson(url) {
  const [value, setValue] = useState(null)
  useEffect(() => { fetch(url).then((r) => r.ok ? r.json() : null).then(setValue).catch(() => setValue(null)) }, [url])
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
function ViewSwitch({ view, setView, hasPoints }) {
  return <div className="view-switch" role="group" aria-label="View">
    <button type="button" className={view === 'temperature' ? 'active' : ''} onClick={() => setView('temperature')}>Temperature demo</button>
    <button type="button" className={view === 'points' ? 'active' : ''} disabled={!hasPoints} onClick={() => setView('points')}>Training points</button>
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
  return <div className="app">
    <header className="header"><h1>AeroTwin</h1><p>Turbine blade heat · 3D viewer</p></header>
    <div className="viewer">
      <Canvas camera={{ position: [-45, 95, 85], fov: 40, near: 0.1, far: 2000 }} dpr={[1, 2]}>
        <color attach="background" args={['#d6dee9']} /><hemisphereLight args={['#ffffff', '#64748b', 0.9]} /><directionalLight position={[80, 120, 60]} intensity={1.2} /><directionalLight position={[-60, -40, -80]} intensity={0.4} />
        <Suspense fallback={null}><Bounds fit clip observe margin={1.4}><group rotation={BLADE_FRAME_ROTATION}><BladeModel profile={profile} ghost={Boolean(showPoints)} />{showPoints && <PointsLayer positions={points.positions} />}<axesHelper args={[30]} renderOrder={2} onUpdate={(axes) => { axes.material.depthTest = false }} /></group></Bounds></Suspense>
        <gridHelper args={[100, 10, '#94a3b8', '#b8c4d4']} /><OrbitControls makeDefault enableDamping />
      </Canvas>
      <GeometryLabel info={info} />
      {showPoints ? <PointsLegend counts={points.counts} meta={points.meta} /> : <Legend metadata={metadata} source={source} time={shownTime} />}
      {!showPoints && <TimeSlider time={time} setTime={setTime} live={source === 'api'} />}
      <ViewSwitch view={view} setView={setView} hasPoints={Boolean(points)} />
    </div>
    <p className="footer">{showPoints ? <>Training points: one seeded batch of the points where the blade PINN checks the heat equation (blue) and the boundary conditions (orange: heated strip, teal and purple: insulated). They are positions, not temperatures. Rebuild with <code>python -m scripts.export_blade_points</code>.</> : <>Colour is an illustrative mapping of Babur’s 1D rod profile across leading-edge-to-trailing-edge chord; it is not a 3D blade thermal solution. Source profile metadata is shown in the legend. Drag to rotate and scroll to zoom. Rebuild geometry with <code>python -m src.geometry.build_blade</code>.</>}</p>
  </div>
}
