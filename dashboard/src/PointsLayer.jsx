import { useMemo } from 'react'
import { POINT_SETS } from './points.js'

// One coloured point cloud per training-point set. Drawn inside the blade-frame group, in mm.
export default function PointsLayer({ positions, size = 1.1 }) {
  const layers = useMemo(() => POINT_SETS.filter(({ key }) => positions?.[key]?.length), [positions])
  return (
    <group>
      {layers.map(({ key, color }) => (
        <points key={key} renderOrder={3}>
          <bufferGeometry>
            <bufferAttribute attach="attributes-position" args={[positions[key], 3]} />
          </bufferGeometry>
          <pointsMaterial color={color} size={size} sizeAttenuation depthWrite={false} />
        </points>
      ))}
    </group>
  )
}
