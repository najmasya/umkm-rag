import { useEffect, useMemo, useState } from 'react'
import { api } from '../api'
import { Banner, Chip, PageHead } from '../components/ui'

export default function Sources() {
  const [data, setData] = useState<any>(null)
  const [prompts, setPrompts] = useState<any[]>([])
  const [domain, setDomain] = useState('')
  const [q, setQ] = useState('')
  useEffect(() => { api.sources().then(setData); api.prompts().then(setPrompts) }, [])
  const items = useMemo(() => (data?.items ?? []).filter((d: any) => (!domain || d.domain === domain) && (!q || (d.document_title ?? '').toLowerCase().includes(q.toLowerCase()) || d.document_id.toLowerCase().includes(q.toLowerCase()))), [data, domain, q])
  if (!data) return <div className="empty">Memuat…</div>
  const short = data.total < data.requirement
  return (
    <>
      <PageHead title="Knowledge Sources" desc="Source register korpus: dokumen resmi, status keberlakuan, dan tanggal efektif yang dipakai filter valid_time." />
      <div className="grid-3" style={{ marginBottom: 16 }}>
        <div className="card"><div className="small muted">Dokumen korpus</div><div className="stat-big">{data.total}</div><div className="small muted">syarat minimum PDF: {data.requirement}</div></div>
        <div className="card" style={{ gridColumn: 'span 2' }}>
          <div className="small muted" style={{ marginBottom: 8 }}>Per domain</div>
          <div className="row">{Object.entries(data.by_domain).map(([k, v]) => <Chip key={k} tone="blue">{data.domain_labels[k] ?? k} · {String(v)}</Chip>)}</div>
        </div>
      </div>
      {short && <div style={{ marginBottom: 14 }}><Banner tone="warn">Jumlah dokumen korpus ({data.total}) di bawah syarat minimum {data.requirement}. Definisi “dokumen” (satu file utuh vs bagian) harus dicatat di ADR.</Banner></div>}
      <div className="card stack">
        <div className="row">
          <input style={{ width: 260 }} placeholder="Cari judul / id…" value={q} onChange={(e) => setQ(e.target.value)} />
          <select style={{ width: 200 }} value={domain} onChange={(e) => setDomain(e.target.value)}><option value="">semua domain</option>{Object.keys(data.by_domain).map((d) => <option key={d} value={d}>{data.domain_labels[d] ?? d}</option>)}</select>
          <span className="muted small">{items.length} dokumen</span>
        </div>
        <div style={{ overflow: 'auto', maxHeight: 520 }}>
          <table className="table">
            <thead><tr><th>ID</th><th>Judul</th><th>Jenis</th><th>Tahun</th><th>Domain</th><th>Status</th><th>Berlaku sejak</th><th>Chunk</th></tr></thead>
            <tbody>{items.map((d: any) => (
              <tr key={d.document_id}>
                <td className="mono">{d.document_id}</td><td style={{ maxWidth: 420 }}>{d.document_title}<div className="small muted">{d.issuing_institution}</div></td>
                <td>{d.document_type}</td><td>{d.publication_year}</td><td>{data.domain_labels[d.domain] ?? d.domain}</td>
                <td><Chip tone={d.status_hukum === 'BERLAKU' ? 'green' : 'warn'}>{d.status_hukum}</Chip></td><td className="mono">{d.effective_date || '—'}</td><td>{d.chunk_count}</td>
              </tr>
            ))}</tbody>
          </table>
        </div>
      </div>
      <div className="card stack" style={{ marginTop: 16 }}>
        <div><h3>Prompt registry</h3><div className="hint">Setiap run mencatat versi dan hash prompt yang dipakai.</div></div>
        <table className="table">
          <thead><tr><th>ID</th><th>Versi</th><th>SHA-256</th><th>File</th></tr></thead>
          <tbody>{prompts.map((p) => <tr key={p.id}><td><b>{p.id}</b></td><td>{p.version}</td><td className="mono">{p.sha256.slice(0, 24)}…</td><td className="mono">{p.path}</td></tr>)}</tbody>
        </table>
        {prompts.map((p) => <details key={p.id}><summary>{p.id}_{p.version}</summary><pre className="json">{p.text}</pre></details>)}
      </div>
    </>
  )
}
