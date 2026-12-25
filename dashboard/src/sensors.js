// Mock sensor positions on the plate (Day 15).
// public/data/sensor_layout.json is exported from Ritika's config/sensor_layout.json by
// scripts/export_sensor_layout.py. The sensors are synthetic, for the Week 3 inverse test; nothing here is a measurement.
export const SENSOR_LAYOUT_FILE = '/data/sensor_layout.json'

// {sensors: [{id, x_mm, y_mm}], ...} -> {sensors: [{id, x_m, y_m, role}], noise_std_K, sample_interval_s, status}
export function parseLayout(json) {
  const list = json?.sensors
  if (!Array.isArray(list) || list.length === 0) throw new Error('Layout has no sensors')
  const seen = new Set()
  const sensors = list.map((s) => {
    const id = String(s?.id ?? '').trim()
    const x = Number(s?.x_mm)
    const y = Number(s?.y_mm)
    if (!id || seen.has(id)) throw new Error(`Sensor ids must be unique and not empty (${id || 'empty'})`)
    if (!Number.isFinite(x) || !Number.isFinite(y)) throw new Error(`Sensor ${id} has no position`)
    seen.add(id)
    return { id, x_m: x / 1000, y_m: y / 1000, role: s.role ?? '' }
  })
  return {
    sensors, noise_std_K: Number(json.noise_std_K), sample_interval_s: Number(json.sample_interval_s),
    status: json.status ?? '', source: json.meta?.exported_from ?? null,
  }
}

// Where a sensor sits on the plate drawing, as CSS percentages from the bottom-left corner. null if off the plate.
export function markerPosition(sensor, length, width) {
  if (!(length > 0 && width > 0)) return null
  const left = (sensor.x_m / length) * 100
  const bottom = (sensor.y_m / width) * 100
  return left >= 0 && left <= 100 && bottom >= 0 && bottom <= 100 ? { left, bottom } : null
}

function cell(axis, v) {
  if (!(v >= axis[0] && v <= axis[axis.length - 1])) return null
  let i = 0
  while (i < axis.length - 2 && axis[i + 1] <= v) i += 1
  return [i, (v - axis[i]) / (axis[i + 1] - axis[i])]
}

// Reference temperature at a sensor: bilinear between the four surrounding nodes of the field shown, so a sensor
// between nodes (5 mm on the 2 mm grid, say) gets a value too. Exact at nodes. null if outside the field.
export function valueAt(field, sensor) {
  const cx = cell(field.x_m, sensor.x_m)
  const cy = cell(field.y_m, sensor.y_m)
  if (!cx || !cy) return null
  const [i, fx] = cx
  const [j, fy] = cy
  const v = (jj, ii) => field.values[jj * field.nx + ii]
  return (1 - fx) * (1 - fy) * v(j, i) + fx * (1 - fy) * v(j, i + 1) + (1 - fx) * fy * v(j + 1, i) + fx * fy * v(j + 1, i + 1)
}
