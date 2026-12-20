import { useEffect, useState } from 'react'
import { NavLink, Outlet } from 'react-router-dom'
import { Bot, FlaskConical, GitCompare, BarChart3, ListChecks, Library, Activity, ArrowLeft } from 'lucide-react'
import { api } from '../api'
import { Logo } from './ui'

const items = [
  { to: 'assistant', icon: Bot, label: 'UMKM Assistant' },
  { to: 'experiments', icon: FlaskConical, label: 'Konfigurasi B0–B6' },
  { to: 'ablations', icon: GitCompare, label: 'Ablation & Hipotesis' },
  { to: 'runs', icon: BarChart3, label: 'Runs & Hasil' },
]
const data = [
  { to: 'benchmark', icon: ListChecks, label: 'Benchmark & Split' },
  { to: 'sources', icon: Library, label: 'Knowledge Sources' },
  { to: 'traces', icon: Activity, label: 'Traces & Log' },
]

export default function AppShell() {
  const [health, setHealth] = useState<any>(null)
  useEffect(() => {
    const load = () => api.health().then(setHealth).catch(() => setHealth({ error: true }))
    load()
    const t = setInterval(load, 15000)
    return () => clearInterval(t)
  }, [])

  const tone = (ok?: boolean) => (ok ? 'ok' : 'bad')
  const live = health?.live_ready

  return (
    <div className="shell">
      <aside className="sidebar">
        <NavLink to="/" className="logo" style={{ paddingBottom: 14 }}>
          <Logo />
        </NavLink>
        <div className="nav-group">Percobaan</div>
        {items.map((i) => (
          <NavLink key={i.to} to={i.to} className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <i.icon size={16} /> {i.label}
          </NavLink>
        ))}
        <div className="nav-group">Data</div>
        {data.map((i) => (
          <NavLink key={i.to} to={i.to} className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <i.icon size={16} /> {i.label}
          </NavLink>
        ))}
        <div className="grow" />
        <div className="status-card">
          <b>Status sistem</b>
          {health?.error ? (
            <span><i className="dot bad" />Backend tidak terjangkau</span>
          ) : (
            <>
              <span><i className={`dot ${tone(health?.qdrant?.ok)}`} />Qdrant</span>
              <span><i className={`dot ${tone(health?.ollama?.ok && health?.ollama?.generator_present)}`} />Ollama · {health?.generator ?? '…'}</span>
              <span><i className={`dot ${tone(health?.index?.ok)}`} />Index vektor</span>
              <span><i className={`dot ${live ? 'ok' : 'warn'}`} />Mode otomatis: <b>{live ? 'live' : 'demo'}</b></span>
            </>
          )}
        </div>
        <NavLink to="/" className="nav-item"><ArrowLeft size={15} /> Kembali ke beranda</NavLink>
      </aside>
      <main className="main">
        <Outlet context={{ health }} />
      </main>
    </div>
  )
}
