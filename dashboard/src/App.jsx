import { OrbitControls } from '@react-three/drei'
import { Canvas } from '@react-three/fiber'

// Axis decision (Day 3): the blade keeps its own frame (x chord, y thickness, z span),
// and the whole blade group is turned -90 degrees about x so the span points up on screen.
// Three.js treats y as "up"; this one rotation maps blade z -> screen up, blade y -> towards the viewer.
const BLADE_FRAME_ROTATION = [-Math.PI / 2, 0, 0]

// Placeholder box to check lights and camera fit. NOT the blade size: that comes from
// config/blade_spec.json (Ritika, Day 4). Sizes in mm, in the blade frame: chord x, thickness y, span z.
const PLACEHOLDER = { chord: 40, thickness: 8, span: 60 }

export default function App() {
  const { chord, thickness, span } = PLACEHOLDER
  return (
    <div className="app">
      <header className="header">
        <h1>AeroTwin</h1>
        <p>Turbine blade heat · 3D viewer (placeholder box, blade arrives on Day 5)</p>
      </header>
      <div className="viewer">
        <Canvas camera={{ position: [120, 80, 140], fov: 40, near: 0.1, far: 2000 }} dpr={[1, 2]}>
          <color attach="background" args={['#d6dee9']} />
          <ambientLight intensity={0.8} />
          <directionalLight position={[80, 120, 60]} intensity={1.1} />
          <directionalLight position={[-80, -40, -60]} intensity={0.35} />
          <group rotation={BLADE_FRAME_ROTATION}>
            <axesHelper args={[50]} />
            <mesh position={[chord / 2, 0, span / 2]}>
              <boxGeometry args={[chord, thickness, span]} />
              <meshStandardMaterial color="#cbd5e1" roughness={0.6} metalness={0.1} transparent opacity={0.85} />
            </mesh>
          </group>
          <gridHelper args={[160, 16, '#94a3b8', '#b8c4d4']} />
          <OrbitControls makeDefault enableDamping target={[20, 30, 0]} />
        </Canvas>
      </div>
      <p className="footer">
        Blade frame shown by the axes: red = x (chord), green = y (thickness), blue = z (span, pointing up).
        Drag to rotate, right-drag to pan, scroll to zoom.
      </p>
    </div>
  )
}
