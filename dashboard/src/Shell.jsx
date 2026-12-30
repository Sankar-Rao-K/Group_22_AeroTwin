import { useEffect, useState } from 'react'
import { STATUS, checkHealth } from './apiStatus.js'

// Day 20: the app shell: a header with the API status, and side navigation between the views.
export const VIEWS = [
  { key: 'overview', label: 'Overview', icon: '◎', title: 'Overview', blurb: 'What AeroTwin is, the set-up it models, and where the project stands.' },
  { key: 'blade', label: 'Blade (3D)', icon: '◆', title: 'Blade viewer', blurb: 'The NACA 0012 blade, coloured by a demonstration mapping of the 1D reference.' },
  { key: 'points', label: 'Training points', icon: '⁘', title: 'PINN training points', blurb: 'Where the blade PINN checks the heat equation and the boundary conditions.' },
  { key: 'plate', label: 'Plate (2D)', icon: '▦', title: 'Plate reference field', blurb: 'The partly heated plate from the finite-difference reference, with the mock sensors.' },
  { key: 'runs', label: 'Runs', icon: '≣', title: 'Stored PINN runs', blurb: 'Training results submitted to the run database.' },
]

export function useApiStatus(intervalMs = 10000) {
  const [status, setStatus] = useState('checking')
  useEffect(() => {
    let stop = false
    let timer
    const tick = async () => {
      const s = await checkHealth()
      if (!stop) { setStatus(s); timer = setTimeout(tick, intervalMs) }
    }
    tick()
    return () => { stop = true; clearTimeout(timer) }
  }, [intervalMs])
  return status
}

export function Header({ status }) {
  const s = STATUS[status] ?? STATUS.checking
  return <header className="topbar">
    <div className="brand">
      <span className="brand-mark" aria-hidden="true">▲</span>
      <div><h1>AeroTwin</h1><p>Digital twin of a heated turbine blade · Group 22</p></div>
    </div>
    <span className={`status-pill ${s.tone}`} title="GET /health on the reference API"><i />{s.label}</span>
  </header>
}

export function Sidebar({ view, setView, disabled = {} }) {
  return <nav className="sidebar" aria-label="Views">
    {VIEWS.map((v) => <button key={v.key} type="button" className={view === v.key ? 'active' : ''} disabled={Boolean(disabled[v.key])}
      title={disabled[v.key] || ''} onClick={() => setView(v.key)}>
      <span className="nav-icon" aria-hidden="true">{v.icon}</span>{v.label}
    </button>)}
    <div className="sidebar-foot">INCONEL 718 · heat equation<br />PINN + finite-difference reference</div>
  </nav>
}

export function PageHead({ view, about, children }) {
  const v = VIEWS.find((x) => x.key === view) ?? VIEWS[0]
  return <div className="page-head">
    <div><h2>{v.title}</h2><p>{v.blurb}</p></div>
    <div className="page-tools">{children}</div>
    {about && <details className="about"><summary>About this view</summary><p>{about}</p></details>}
  </div>
}
