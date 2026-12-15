import { Suspense, useEffect, useState } from 'react'
import { Bounds, OrbitControls } from '@react-three/drei'
import { Canvas } from '@react-three/fiber'
import BladeModel from './BladeModel.jsx'

// Axis decision (Day 3): the blade keeps its own frame (x chord, y thickness, z span),
// and the whole blade group is turned -90 degrees about x so the span points up on screen.
const BLADE_FRAME_ROTATION = [-Math.PI / 2, 0, 0]

// Size, mesh checks and source, written next to the mesh by src/geometry/build_blade.py.
function useBladeInfo(url = '/models/blade.json') {
  const [info, setInfo] = useState(null)
  useEffect(() => {
    fetch(url)
      .then((r) => (r.ok ? r.json() : null))
      .then(setInfo)
      .catch(() => setInfo(null))
  }, [url])
  return info
}

function GeometryLabel({ info }) {
  if (!info) return null
  return (
    <div className="geometry-label">
      <strong>Week 1 geometry · simplified shape</strong>
      <span>
        {info.profile}, chord {info.chord_mm} mm, span {info.span_mm} mm, max thickness{' '}
        {info.max_thickness_mm.toFixed(2)} mm
      </span>
      <span>Sizes: {info.size_source}. Symmetric section, constant chord, no twist.</span>
      <span>
        Mesh: {info.vertices} vertices, {info.faces} triangles, {info.watertight ? 'closed' : 'NOT closed'}
      </span>
    </div>
  )
}

export default function App() {
  const info = useBladeInfo()
  return (
    <div className="app">
      <header className="header">
        <h1>AeroTwin</h1>
        <p>Turbine blade heat · 3D viewer</p>
      </header>
      <div className="viewer">
        <Canvas camera={{ position: [-45, 95, 85], fov: 40, near: 0.1, far: 2000 }} dpr={[1, 2]}>
          <color attach="background" args={['#d6dee9']} />
          <hemisphereLight args={['#ffffff', '#64748b', 0.9]} />
          <directionalLight position={[80, 120, 60]} intensity={1.2} />
          <directionalLight position={[-60, -40, -80]} intensity={0.4} />
          <Suspense fallback={null}>
            <Bounds fit clip observe margin={1.4}>
              <group rotation={BLADE_FRAME_ROTATION}>
                <BladeModel />
                {/* drawn on top of the blade, so the axes stay visible where they run inside it */}
                <axesHelper
                  args={[30]}
                  renderOrder={2}
                  onUpdate={(axes) => {
                    axes.material.depthTest = false
                  }}
                />
              </group>
            </Bounds>
          </Suspense>
          <gridHelper args={[100, 10, '#94a3b8', '#b8c4d4']} />
          <OrbitControls makeDefault enableDamping />
        </Canvas>
        <GeometryLabel info={info} />
      </div>
      <p className="footer">
        Drag to rotate, scroll to zoom. Axes (30 mm, from the leading edge at the root): red = x (chord, from the leading edge), green = y (thickness),
        blue = z (span, up from the root). Rebuild the mesh with <code>python -m src.geometry.build_blade</code>.
      </p>
    </div>
  )
}
