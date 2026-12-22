import { useMemo } from 'react'
import { useLoader } from '@react-three/fiber'
import * as THREE from 'three'
import { STLLoader } from 'three/examples/jsm/loaders/STLLoader.js'
import { toCreasedNormals } from 'three/examples/jsm/utils/BufferGeometryUtils.js'
import { temperatureAtChord, temperatureToColor } from './colormap.js'

export const BLADE_URL = '/models/blade.stl'
const CREASE_ANGLE = Math.PI / 6

// ghost: plain see-through grey, so training points inside the blade can be seen
export default function BladeModel({ url = BLADE_URL, profile = [], showTriangles = false, ghost = false }) {
  const raw = useLoader(STLLoader, url)
  const geometry = useMemo(() => {
    const mesh = toCreasedNormals(raw, CREASE_ANGLE)
    const positions = mesh.getAttribute('position')
    const xs = Array.from(positions.array).filter((_, i) => i % 3 === 0)
    const minX = Math.min(...xs)
    const spanX = Math.max(...xs) - minX || 1
    const colors = []
    for (let i = 0; i < positions.count; i += 1) {
      const fraction = (positions.getX(i) - minX) / spanX
      const color = new THREE.Color(temperatureToColor(temperatureAtChord(profile, fraction)))
      colors.push(color.r, color.g, color.b)
    }
    mesh.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3))
    return mesh
  }, [raw, profile])
  return (
    <group>
      <mesh geometry={geometry}>
        {/* separate keys, so React builds a new material instead of patching vertexColors/transparent in place */}
        {ghost
          ? <meshStandardMaterial key="ghost" color="#cbd5e1" transparent opacity={0.22} depthWrite={false} roughness={0.6} />
          : <meshStandardMaterial key="solid" vertexColors roughness={0.5} metalness={0.12} />}
      </mesh>
      {showTriangles && <mesh geometry={geometry}><meshBasicMaterial color="#334155" wireframe transparent opacity={0.25} /></mesh>}
    </group>
  )
}
