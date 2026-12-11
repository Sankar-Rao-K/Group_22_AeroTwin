import { OrbitControls } from '@react-three/drei'
import { Canvas } from '@react-three/fiber'

// Day 2: an empty 3D scene with camera controls. The blade mesh goes in here on Day 5,
// using the size Ritika sets in config/blade_spec.json on Day 4. Units are millimetres.
export default function App() {
  return (
    <div className="app">
      <header className="header">
        <h1>AeroTwin</h1>
        <p>Turbine blade heat · 3D viewer (empty scene for now)</p>
      </header>
      <div className="viewer">
        <Canvas camera={{ position: [70, 45, 95], fov: 40, near: 0.1, far: 2000 }} dpr={[1, 2]}>
          <color attach="background" args={['#d6dee9']} />
          <ambientLight intensity={0.6} />
          <directionalLight position={[80, 120, 60]} intensity={1} />
          <axesHelper args={[40]} />
          <gridHelper args={[160, 16, '#94a3b8', '#b8c4d4']} />
          <OrbitControls makeDefault enableDamping />
        </Canvas>
      </div>
      <p className="footer">Drag to rotate, right-drag to pan, scroll to zoom. Red = x, green = y (up in Three.js), blue = z.</p>
    </div>
  )
}
