import { useEffect, useState } from 'react'
import { barFraction, loadRuns, METRICS, sortRuns } from './runsSource.js'

const CASE_LABEL = { rod_1d: 'rod', rod_1d_day9: 'rod (Day 9)', plate_partial_2d: 'plate, partial', plate_default_2d: 'plate, full edge' }
const fmt = (v, d = 2) => (v == null ? '–' : v.toFixed(d))
const when = (iso) => (iso ? iso.slice(0, 16).replace('T', ' ') : '–')

// Day 13: the PINN runs stored in Babur's database, so training results show up next to the reference views.
export default function RunsPanel() {
  const [state, setState] = useState({ source: 'loading', runs: [] })
  const [kase, setKase] = useState('')
  const [key, setKey] = useState('rmse_K')
  const [reload, setReload] = useState(0)
  useEffect(() => {
    const controller = new AbortController()
    loadRuns({ kase: kase || null, signal: controller.signal }).then((r) => { if (!controller.signal.aborted) setState(r) })
    return () => controller.abort()
  }, [kase, reload])
  const runs = sortRuns(state.runs, key)
  const smoke = runs.filter((r) => r.smoke).length
  return <div className="runs-panel">
    <div className="runs-head">
      <div>
        <h2>Stored PINN runs</h2>
        <p>From the API's database (<code>GET /runs/pinn</code>). Errors are against Babur's finite-difference reference.
          Runs are unverified submissions: read them as reported, not as checked.</p>
      </div>
      <div className="runs-controls">
        <label>Case <select value={kase} onChange={(e) => setKase(e.target.value)}>
          <option value="">all</option>{Object.entries(CASE_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
        </select></label>
        <label>Sort by <select value={key} onChange={(e) => setKey(e.target.value)}>
          {Object.entries(METRICS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
        </select></label>
        <button type="button" onClick={() => setReload((n) => n + 1)}>Reload</button>
      </div>
    </div>
    {state.source === 'loading' && <p className="runs-empty">Loading…</p>}
    {state.source === 'none' && <p className="runs-empty">The API isn't answering, so no runs can be shown. Start it with <code>uvicorn api.main:app</code> and press Reload.</p>}
    {state.source === 'api' && runs.length === 0 && <p className="runs-empty">No runs stored yet. After a training run, <code>python -m scripts.submit_runs results/day12</code> sends the results here.</p>}
    {runs.length > 0 && <>
      {smoke > 0 && <p className="runs-warning">{smoke} of {runs.length} runs are smoke runs: a few steps to check the code works. Their errors are meaningless.</p>}
      <table className="runs-table">
        <thead><tr><th>#</th><th>stored (UTC)</th><th>case</th><th>variant</th><th>steps</th><th>seed</th>
          <th>RMSE K</th><th>away RMSE K</th><th>max K</th><th className="runs-bar-col">{METRICS[key]}</th></tr></thead>
        <tbody>{runs.map((r) => <tr key={r.id} className={r.smoke ? 'smoke' : ''}>
          <td>{r.id}</td><td>{when(r.created_at)}</td><td>{CASE_LABEL[r.case] ?? r.case}</td>
          <td>{r.variant ?? '–'}{r.smoke && <span className="badge">smoke</span>}</td>
          <td>{r.adam_steps ?? '–'}</td><td>{r.seed ?? '–'}</td>
          <td>{fmt(r.rmse_K)}</td><td>{fmt(r.aligned_away_rmse_K)}</td><td>{fmt(r.max_abs_K, 1)}</td>
          <td className="runs-bar-col"><div className="runs-bar" style={{ width: `${100 * barFraction(r[key], runs, key)}%` }} /></td>
        </tr>)}</tbody>
      </table>
    </>}
  </div>
}
