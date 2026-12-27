// Training-point sets for the blade PINN, exported by scripts/export_blade_points.py (mm, blade frame).

export const POINT_SETS = [
  { key: 'interior', label: 'Interior (heat equation)', color: '#2563eb' },
  { key: 'heated_surface', label: 'Heated leading-edge strip', color: '#f97316' },
  { key: 'insulated_surface', label: 'Insulated side surface', color: '#0d9488' },
  { key: 'caps', label: 'Root and tip caps (insulated)', color: '#a855f7' },
]

// Checks the file and returns { key: Float32Array of x, y, z, ... } plus counts.
export function parsePointSets(data) {
  if (!data || typeof data !== 'object' || !data.sets) throw new Error('Expected an object with "sets"')
  const positions = {}
  const counts = {}
  for (const { key } of POINT_SETS) {
    const points = data.sets[key]
    if (!Array.isArray(points)) throw new Error(`Missing point set "${key}"`)
    const flat = new Float32Array(points.length * 3)
    points.forEach((p, i) => {
      if (!Array.isArray(p) || p.length !== 3 || !p.every(Number.isFinite)) throw new Error(`Bad point ${i} in "${key}"`)
      flat.set(p, i * 3)
    })
    positions[key] = flat
    counts[key] = points.length
  }
  return { positions, counts }
}

// Bounding box of every set together, in mm: used to check the points sit on the blade.
export function boundsOf(positions) {
  const lo = [Infinity, Infinity, Infinity]
  const hi = [-Infinity, -Infinity, -Infinity]
  for (const flat of Object.values(positions)) {
    for (let i = 0; i < flat.length; i += 1) {
      const axis = i % 3
      lo[axis] = Math.min(lo[axis], flat[i])
      hi[axis] = Math.max(hi[axis], flat[i])
    }
  }
  return { lo, hi }
}
