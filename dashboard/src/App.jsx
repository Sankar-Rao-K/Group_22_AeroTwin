import { Suspense } from 'react'
import { OrbitControls } from '@react-three/drei'
import { Canvas, useLoader } from '@react-three/fiber'
import { STLLoader } from 'three/examples/jsm/loaders/STLLoader.js'

// Axis decision (Day 3): the blade keeps its own frame (x chord, y thickness, z span),
// and the whole blade group is turned -90 degrees about x so the span points up on screen.
const BLADE_FRAME_ROTATION = [-Math.PI / 2, 0, 0]

// Day 4: the shape now comes from a file written by src/geometry/blade_mesh.py (units: mm,
// blade frame). Today it is the placeholder box (40 x 8 x 60 mm), NOT the blade size;
// the NACA blade replaces it once Ritika's profile and blade spec are merged.
const MODEL_URL = '/models/placeholder_box.stl'

function MeshFromFile({ url }) {
  const geometry = useLoader(STLLoader, url)
  return (
    <mesh geometry={geometry}>
      <meshStandardMaterial color="#cbd5e1" roughness={0.6} metalness={0.1} transparent opacity={0.8} />
    </mesh>
  )
}

function Wireframe({ url }) {
  const geometry = useLoader(STLLoader, url)
  return (
    <mesh geometry={geometry}>
      <meshBasicMaterial color="#475569" wireframe />
    </mesh>
  )
}

export default function App() {
  return (
    <div className="app">
      <header className="header">
        <h1>AeroTwin</h1>
        <p>Turbine blade heat · 3D viewer (mesh loaded from file; placeholder box until the blade is merged)</p>
      </header>
      <div className="viewer">
        <Canvas camera={{ position: [120, 80, 140], fov: 40, near: 0.1, far: 2000 }} dpr={[1, 2]}>
          <color attach="background" args={['#d6dee9']} />
          <ambientLight intensity={0.8} />
          <directionalLight position={[80, 120, 60]} intensity={1.1} />
          <directionalLight position={[-80, -40, -60]} intensity={0.35} />
          <group rotation={BLADE_FRAME_ROTATION}>
            <axesHelper args={[50]} />
            <Suspense fallback={null}>
              <MeshFromFile url={MODEL_URL} />
              <Wireframe url={MODEL_URL} />
            </Suspense>
          </group>
          <gridHelper args={[160, 16, '#94a3b8', '#b8c4d4']} />
          <OrbitControls makeDefault enableDamping target={[20, 30, 0]} />
        </Canvas>
      </div>
      <p className="footer">
        Mesh file: {MODEL_URL} (written by <code>python -m src.geometry.blade_mesh</code>). Axes: red = x (chord),
        green = y (thickness), blue = z (span, up). Dark lines are the triangles of the mesh.
      </p>
    </div>
  )
}
