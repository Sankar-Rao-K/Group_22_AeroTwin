import { STATIC_SETUP, STATUS_ITEMS, TEAM, alphaOf, diffusionLengthMm, setupFromConfig } from './overview.js'

const fmt = (v, d = 0) => (v == null ? '–' : Number(v).toFixed(d))

// Day 20: the landing page. The set-up is live from GET /reference/config when the API runs, otherwise the copy in overview.js.
export default function Overview({ apiConfig, goTo }) {
  const live = setupFromConfig(apiConfig?.config)
  const s = live ?? STATIC_SETUP
  const a = alphaOf(s)
  const L = diffusionLengthMm(s)
  return <div className="overview">
    <section className="card hero">
      <h3>A physics-informed digital twin</h3>
      <p>A neural network (PINN) learns the temperature T(x, y, t) inside a heated part by being trained to obey the heat
        equation <b>∂T/∂t = α∇²T</b> and its boundary conditions. A finite-difference solver is the reference it is checked
        against, and this dashboard shows both.</p>
      <div className="hero-actions">
        <button type="button" onClick={() => goTo('blade')}>Open the blade</button>
        <button type="button" onClick={() => goTo('plate')}>Open the plate field</button>
      </div>
    </section>

    <section className="card">
      <h3>Set-up <small>{live ? 'live from the API' : 'from config/material_config.json'}</small></h3>
      <dl className="facts">
        <dt>Material</dt><dd>{s.material}</dd>
        <dt>k, ρ, c<sub>p</sub></dt><dd>{fmt(s.k, 1)} W/(m·K), {fmt(s.rho)} kg/m³, {fmt(s.cp)} J/(kg·K)</dd>
        <dt>α = k/(ρc<sub>p</sub>)</dt><dd>{a ? `${(a * 1e6).toFixed(2)} × 10⁻⁶ m²/s` : '–'}</dd>
        <dt>Heating</dt><dd>{fmt(s.initial_K)} K, hot edge ramps to {fmt(s.hot_K)} K over {fmt(s.ramp_s)} s; {fmt(s.duration_s)} s run</dd>
        <dt>Plate</dt><dd>{fmt(s.plate_mm[0])} × {fmt(s.plate_mm[1])} mm, heated band {fmt(s.band_mm[0])}–{fmt(s.band_mm[1])} mm</dd>
        <dt>Blade</dt><dd>NACA 0012, chord 42.4 mm, span 62.8 mm (NASA CR-165608)</dd>
        <dt>Heat reach</dt><dd>√(αt) ≈ {L ? L.toFixed(1) : '–'} mm in {fmt(s.duration_s)} s: the action is near the heated edge</dd>
      </dl>
    </section>

    <section className="card">
      <h3>Where it stands</h3>
      <ul className="status-list">{STATUS_ITEMS.map((x) => <li key={x.text} className={x.done ? 'done' : 'todo'}><i>{x.done ? '✓' : '…'}</i>{x.text}</li>)}</ul>
    </section>

    <section className="card wide">
      <h3>How the parts connect</h3>
      <div className="flow">
        <div className="node"><b>Config</b><span>sourced material data, boundary conditions</span></div><i>→</i>
        <div className="node"><b>Reference solver</b><span>finite differences, rod and plate</span></div><i>→</i>
        <div className="node"><b>API + database</b><span>FastAPI, SQLite run store</span></div><i>→</i>
        <div className="node accent"><b>Dashboard</b><span>React + Three.js</span></div>
      </div>
      <div className="flow second">
        <div className="node"><b>PINN training</b><span>PyTorch, DeepXDE</span></div><i>→</i>
        <div className="node"><b>Evaluation</b><span>errors against the reference</span></div><i>→</i>
        <div className="node"><b>submit_runs</b><span>validated, then stored</span></div><i>→</i>
        <div className="node accent"><b>Runs view</b><span>results next to the reference</span></div>
      </div>
    </section>

    <section className="card wide">
      <h3>Team</h3>
      <ul className="team">{TEAM.map((t) => <li key={t.name}><b>{t.name}</b><span>{t.role}</span></li>)}</ul>
    </section>
  </div>
}
