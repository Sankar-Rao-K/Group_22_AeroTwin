import { POINT_SETS } from './points.js'

export default function PointsLegend({ counts, meta }) {
  return (
    <aside className="temperature-legend" aria-label="Training points legend">
      <strong>Blade training points (one batch)</strong>
      <span>Where the PINN checks the heat equation and the boundary conditions</span>
      {POINT_SETS.map(({ key, label, color }) => (
        <div className="points-row" key={key}>
          <i style={{ background: color }} />
          <span>{label}</span>
          <b>{counts?.[key] ?? 0}</b>
        </div>
      ))}
      {meta && <small>seed {meta.seed} · heated strip x ≤ {meta.hot_x_mm} mm</small>}
      <small>Points only, not temperatures</small>
    </aside>
  )
}
