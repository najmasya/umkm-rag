import { useEffect, useState } from 'react'
import { Lock } from 'lucide-react'
import { api } from '../api'
import { Banner, Chip, PageHead } from '../components/ui'

export default function Benchmark() {
  const [cfg, setCfg] = useState<any>(null)
  const [data, setData] = useState<any>(null)
  const [split, setSplit] = useState('')
  const [slice, setSlice] = useState('')
  const [q, setQ] = useState('')
  const [open, setOpen] = useState<string | null>(null)
  const [msg, setMsg] = useState('')

  const loadCfg = () => api.config().then(setCfg)
  useEffect(() => { loadCfg() }, [])
  useEffect(() => { api.benchmark({ split, slice, q, limit: 100 }).then(setData) }, [split, slice, q])

  async function lock() {
    if (!confirm('Lock split test? Hash dicatat dan perubahan setelahnya dilarang.')) return
    try { await api.lockSplit(); setMsg('Split test di-lock.'); loadCfg() } catch (e: any) { setMsg(e.message) }
  }
  const st = cfg?.split
  const stats = data?.stats

  return (
    <>
      <PageHead title="Benchmark & Split" desc="100 instance benchmark v2 dengan stratified split deterministik test:train:dev = 70:15:15 (merata untuk unanswerable & topik). Hash SHA-256 manifest dicatat saat test di-lock; run test hanya boleh setelah lock." />
      {st && (
        <div className="grid-3" style={{ marginBottom: 16 }}>
          <div className="card"><div className="small muted">Instance</div><div className="stat-big">{stats?.total ?? '…'}</div><div className="small muted">{stats?.answerable} answerable · {stats ? stats.total - stats.answerable : ''} unanswerable · {stats?.with_gold_chunks} dengan gold chunk</div></div>
          <div className="card"><div className="small muted">Split (test / train / dev)</div><div className="stat-big">{stats?.by_split?.test ?? 0} / {stats?.by_split?.train ?? 0} / {stats?.by_split?.dev ?? 0}</div><div className="small muted">stratified 70:15:15 · unanswerable {stats?.by_split_detail?.test?.unanswerable ?? 0}/{stats?.by_split_detail?.train?.unanswerable ?? 0}/{stats?.by_split_detail?.dev?.unanswerable ?? 0}</div></div>
          <div className="card stack">
            <div className="small muted">Status lock test</div>
            {st.locked ? (
              <>
                <div className="row"><Chip tone={st.intact ? 'green' : 'bad'}><Lock size={11} /> {st.intact ? 'LOCKED · utuh' : 'BERUBAH sejak lock'}</Chip></div>
                <div className="mono small">test sha256 {st.lock.test.sha256.slice(0, 20)}…<br />dikunci {st.lock.locked_at.slice(0, 16).replace('T', ' ')}</div>
              </>
            ) : (
              <>
                <Chip tone="warn">belum di-lock</Chip>
                <div className="mono small">test sha256 {st.current.test.sha256.slice(0, 20)}…</div>
                <button className="btn btn-dark btn-sm" onClick={lock}><Lock size={12} /> Lock split test</button>
              </>
            )}
          </div>
        </div>
      )}
      {msg && <div style={{ marginBottom: 12 }}><Banner tone="info">{msg}</Banner></div>}
      {cfg && cfg.benchmark.total < 100 && <Banner tone="warn">Benchmark kurang dari 100 instance (syarat minimum PDF).</Banner>}

      <div className="card stack">
        <div className="row">
          <input style={{ width: 260 }} placeholder="Cari id / pertanyaan…" value={q} onChange={(e) => setQ(e.target.value)} />
          <select style={{ width: 145 }} value={split} onChange={(e) => setSplit(e.target.value)}><option value="">semua split</option><option value="test">test (70)</option><option value="train">train (15)</option><option value="dev">dev (15)</option></select>
          <select style={{ width: 190 }} value={slice} onChange={(e) => setSlice(e.target.value)}>
            <option value="">semua slice</option>
            {stats && Object.entries(stats.by_slice).map(([k, v]) => <option key={k} value={k}>{k} ({String(v)})</option>)}
          </select>
          <span className="muted small">{data?.total ?? 0} instance</span>
        </div>
        <div style={{ overflow: 'auto', maxHeight: 560 }}>
          <table className="table">
            <thead><tr><th>ID</th><th>Pertanyaan</th><th>Slice</th><th>Sulit</th><th>Split</th><th>Gold</th></tr></thead>
            <tbody>
              {data?.items.map((r: any) => (
                <>
                  <tr key={r.id} className="clickable" onClick={() => setOpen(open === r.id ? null : r.id)}>
                    <td className="mono">{r.id}</td><td style={{ maxWidth: 520 }}>{r.question}</td>
                    <td><Chip tone={r.slice === 'no-evidence' ? 'warn' : 'blue'}>{r.slice}</Chip></td><td>{r.difficulty}</td>
                    <td><Chip tone={r.split === 'test' ? 'bad' : r.split === 'train' ? 'blue' : 'green'}>{r.split}</Chip></td>
                    <td className="small">{r.gold_docs.length} doc · {r.gold_chunks.length} chunk</td>
                  </tr>
                  {open === r.id && (
                    <tr key={r.id + 'x'}><td colSpan={6} style={{ background: '#f9fbfc' }}>
                      <dl className="kv"><dt>Jawaban acuan</dt><dd>{r.expected_answer}</dd><dt>Rujukan final</dt><dd>{r.relevant_final || '—'}</dd><dt>Verdict acuan</dt><dd><Chip tone={r.gold_verdict === 'SUPPORTED' ? 'green' : r.gold_verdict === 'REFUTED' ? 'bad' : 'warn'} mono>{r.gold_verdict}</Chip></dd><dt>Gold docs</dt><dd className="mono">{r.gold_docs.join(', ') || '—'}</dd><dt>Gold chunks</dt><dd className="mono">{r.gold_chunks.join(', ') || '—'}</dd><dt>Kualitas gold</dt><dd>{r.gold_level} · {r.gold_quality}</dd></dl>
                    </td></tr>
                  )}
                </>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </>
  )
}
