import { Suspense, useEffect, useState } from 'react'
import { Bounds, OrbitControls } from '@react-three/drei'
import { Canvas } from '@react-three/fiber'
import BladeModel from './BladeModel.jsx'
import Legend from './Legend.jsx'
import { parseProfileCsv } from './colormap.js'

const BLADE_FRAME_ROTATION = [-Math.PI / 2, 0, 0]

function useJson(url) {
  const [value, setValue] = useState(null)
  useEffect(() => { fetch(url).then((r) => r.ok ? r.json() : null).then(setValue).catch(() => setValue(null)) }, [url])
  return value
}
function useProfile() {
  const [profile, setProfile] = useState([])
  useEffect(() => { fetch('/data/profile_10s.csv').then((r) => { if (!r.ok) throw new Error('profile unavailable'); return r.text() }).then(parseProfileCsv).then(setProfile).catch(() => setProfile([])) }, [])
  return profile
}
function GeometryLabel({ info }) {
  if (!info) return null
  return <div className="geometry-label"><strong>Week 1 geometry · simplified shape</strong><span>{info.profile}, chord {info.chord_mm} mm, span {info.span_mm} mm, max thickness {info.max_thickness_mm.toFixed(2)} mm</span><span>Sizes: {info.size_source}. Symmetric section, constant chord, no twist.</span><span>Mesh: {info.vertices} vertices, {info.faces} triangles, {info.watertight ? 'closed' : 'NOT closed'}</span></div>
}
export default function App() {
  const info = useJson('/models/blade.json')
  const metadata = useJson('/data/profile_metadata.json')
  const profile = useProfile()
  return <div className="app">
    <header className="header"><h1>AeroTwin</h1><p>Turbine blade heat · 3D viewer</p></header>
    <div className="viewer">
      <Canvas camera={{ position: [-45, 95, 85], fov: 40, near: 0.1, far: 2000 }} dpr={[1, 2]}>
        <color attach="background" args={['#d6dee9']} /><hemisphereLight args={['#ffffff', '#64748b', 0.9]} /><directionalLight position={[80, 120, 60]} intensity={1.2} /><directionalLight position={[-60, -40, -80]} intensity={0.4} />
        <Suspense fallback={null}><Bounds fit clip observe margin={1.4}><group rotation={BLADE_FRAME_ROTATION}><BladeModel profile={profile} /><axesHelper args={[30]} renderOrder={2} onUpdate={(axes) => { axes.material.depthTest = false }} /></group></Bounds></Suspense>
        <gridHelper args={[100, 10, '#94a3b8', '#b8c4d4']} /><OrbitControls makeDefault enableDamping />
      </Canvas>
      <GeometryLabel info={info} /><Legend metadata={metadata} />
    </div>
    <p className="footer">Colour is an illustrative mapping of Babur’s 1D rod profile across leading-edge-to-trailing-edge chord; it is not a 3D blade thermal solution. Source profile metadata is shown in the legend. Drag to rotate and scroll to zoom. Rebuild geometry with <code>python -m src.geometry.build_blade</code>.</p>
  </div>
}
