import { useEffect, useState } from 'react'
import { api, VerifyResult } from '../api'
import { Chip, PageHead, VerdictBadge } from '../components/ui'

export default function Traces() {
  const [rows, setRows] = useState<any[]>([])
  const [sel, setSel] = useState<VerifyResult | null>(null)
  useEffect(() => { api.traces().then(setRows) }, [])
  return (
    <>
      <PageHead title="Traces & Log" desc="Log terstruktur per request: konfigurasi, versi, retrieval, verdict, token, latensi, fallback. Klik baris untuk melihat trace langkah demi langkah." />
      <div className="grid-2" style={{ alignItems: 'start' }}>
        <div className="card" style={{ padding: 0, overflow: 'auto', maxHeight: 640 }}>
          <table className="table">
            <thead><tr><th>Waktu</th><th>Config</th><th>Klaim</th><th>Verdict</th><th>ms</th></tr></thead>
            <tbody>
              {rows.length === 0 && <tr><td colSpan={5}><div className="empty">Belum ada request.</div></td></tr>}
              {rows.map((r) => (
                <tr key={r.trace_id} className="clickable" onClick={() => api.trace(r.trace_id).then(setSel)}>
                  <td className="mono small">{r.at.slice(5).replace('T', ' ')}</td><td><Chip mono tone={r.mode === 'demo' ? 'warn' : 'green'}>{r.variant_id ?? r.config_id}</Chip></td>
                  <td style={{ maxWidth: 260 }}>{r.claim}</td><td><VerdictBadge verdict={r.verdict} /></td><td className="mono">{Math.round(r.latency_ms)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="card">
          {!sel ? <div className="empty">Pilih trace.</div> : (
            <div className="stack">
              <div className="row"><h3 style={{ margin: 0 }}>{sel.trace_id}</h3><Chip mono>{sel.config_id}</Chip><Chip tone={sel.demo ? 'warn' : 'green'}>{sel.mode}</Chip></div>
              {sel.trace.map((s, i) => (
                <div className="trace-step" key={i}><i /><div><b>{s.step}</b><div className="small muted">{Object.entries(s).filter(([k]) => !['step', 'at_ms', 'duration_ms'].includes(k)).map(([k, v]) => `${k}=${typeof v === 'object' ? JSON.stringify(v) : v}`).join(' · ').slice(0, 260)}</div></div><span className="mono muted">{s.duration_ms} ms</span></div>
              ))}
              <details><summary>Usage & versi</summary><pre className="json">{JSON.stringify({ usage: sel.usage, fallbacks: sel.fallbacks, versions: sel.versions }, null, 2)}</pre></details>
              <details><summary>Kontrak JSON</summary><pre className="json">{JSON.stringify(sel.contract, null, 2)}</pre></details>
            </div>
          )}
        </div>
      </div>
    </>
  )
}
