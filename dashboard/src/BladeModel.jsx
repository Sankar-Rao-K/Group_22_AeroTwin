import { useMemo } from 'react'
import { useLoader } from '@react-three/fiber'
import { STLLoader } from 'three/examples/jsm/loaders/STLLoader.js'
import { toCreasedNormals } from 'three/examples/jsm/utils/BufferGeometryUtils.js'

// Blade mesh written by `python -m src.geometry.build_blade` (mm, blade frame:
// x chord from the leading edge, y thickness, z span from the root).
export const BLADE_URL = '/models/blade.stl'

// STL stores one normal per triangle, so the curved surface would look faceted.
// Creased normals smooth it but keep the sharp edges (trailing edge, root and tip caps).
const CREASE_ANGLE = Math.PI / 6

export default function BladeModel({ url = BLADE_URL, showTriangles = false }) {
  const raw = useLoader(STLLoader, url)
  const geometry = useMemo(() => toCreasedNormals(raw, CREASE_ANGLE), [raw])
  return (
    <group>
      <mesh geometry={geometry}>
        <meshStandardMaterial color="#cbd5e1" roughness={0.45} metalness={0.25} />
      </mesh>
      {showTriangles && (
        <mesh geometry={geometry}>
          <meshBasicMaterial color="#334155" wireframe transparent opacity={0.25} />
        </mesh>
      )}
    </group>
  )
}
