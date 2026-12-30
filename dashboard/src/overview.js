// Day 20: facts for the Overview page. When the API runs, the set-up comes live from GET /reference/config;
// otherwise these values are shown. They are copied from config/material_config.json, and
// overview.test.js fails if the two ever disagree.
export const STATIC_SETUP = {
  material: 'INCONEL 718 at 21 °C (SMC-045)',
  k: 11.4, rho: 8190, cp: 435,
  initial_K: 300, hot_K: 800, ramp_s: 1, duration_s: 10,
  plate_mm: [100, 50], band_mm: [15, 35], rod_mm: 100,
}

const mm = (m) => Math.round(Number(m) * 10000) / 10

export function setupFromConfig(config) {
  const m = config?.material, c = config?.conditions, s = config?.simulation, g = config?.geometry
  const band = config?.boundaries?.plate_partial
  if (!m || !c || !s) return null
  const n = (v) => (Number.isFinite(Number(v)) ? Number(v) : null)
  return {
    material: m.name ? `${m.name}` : STATIC_SETUP.material,
    k: n(m.thermal_conductivity), rho: n(m.density), cp: n(m.specific_heat_capacity),
    initial_K: n(c.initial_temperature), hot_K: n(c.hot_boundary_temperature), ramp_s: n(c.heating_ramp_seconds),
    duration_s: n(s.duration),
    plate_mm: g?.length && g?.width ? [mm(g.length), mm(g.width)] : STATIC_SETUP.plate_mm,
    band_mm: band?.heated_y_min_m != null ? [mm(band.heated_y_min_m), mm(band.heated_y_max_m)] : STATIC_SETUP.band_mm,
    rod_mm: g?.length ? mm(g.length) : STATIC_SETUP.rod_mm,
  }
}

export const alphaOf = (s) => (s?.k && s?.rho && s?.cp ? s.k / (s.rho * s.cp) : null)

// Heat travels roughly sqrt(alpha t) in time t: why everything interesting happens near the heated edge.
export const diffusionLengthMm = (s) => {
  const a = alphaOf(s)
  return a && s.duration_s ? Math.sqrt(a * s.duration_s) * 1000 : null
}

export const STATUS_ITEMS = [
  { done: true, text: 'Finite-difference reference for rod and plate, validated, with an aligned grid (Babur)' },
  { done: true, text: 'Sourced material data, boundary conditions and training-point sets (Ritika)' },
  { done: true, text: 'PINN, training loop, DeepXDE comparison and inverse-problem code (Pavan)' },
  { done: true, text: 'API, run database and this dashboard (Babur, Shankar)' },
  { done: true, text: 'Synthetic sensor layout and readings for the inverse test (Ritika, Babur)' },
  { done: false, text: 'Full PINN training runs: not run yet, so no PINN accuracy is claimed' },
  { done: false, text: 'Inverse α estimate from the sensor readings: code ready, runs pending' },
]

export const TEAM = [
  { name: 'Pavan', role: 'Team lead · equations and PINN' },
  { name: 'Ritika', role: 'Physics settings, config, training points, sensors' },
  { name: 'Babur', role: 'Reference solver, API and database, sensor readings' },
  { name: 'Shankar', role: 'Geometry, grids, dashboard · repository' },
]
