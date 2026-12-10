import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Lock, Play, Save } from 'lucide-react'
import { AblationDef, api, Catalog, Run, pct, num } from '../api'
import { Banner, Chip, PageHead, SpecFlags } from '../components/ui'
import { RunOptions, useRunOpts } from '../components/RunOptions'

function AblationCard({ a, opts, runs, onChanged }: { a: AblationDef; opts: any; runs: Run[]; onChanged: () => void }) {
  const nav = useNavigate()
  const [text, setText] = useState(a.hypothesis.text)
  const [msg, setMsg] = useState('')
  const [busy, setBusy] = useState(false)
  const [open, setOpen] = useState(false)
  const [metric, setMetric] = useState<'doc_recall@10' | 'chunk_recall@10' | 'chunk_ndcg@10' | 'passage_recall' | 'macro_f1' | 'groundedness' | 'unsupported_claim_rate' | 'tool_correctness' | 'context_tokens_used' | 'latency_mean_ms'>('doc_recall@10')
  const dirty = text !== a.hypothesis.text
  const runnable = a.variants.filter((v) => v.issues.length === 0)

  const latestByVariant = a.variants.map((v) => ({
    variant: v,
    run: runs.find((r) => r.manifest.variant_id === v.id),
  }))
  const hasResults = latestByVariant.some((x) => x.run?.summary)
  const maxVal = Math.max(0.0001, ...latestByVariant.map((x) => x.run?.summary?.overall?.[metric]?.mean ?? 0))

  async function save() {
    try { await api.saveHypothesis(a.id, text); setMsg('Hipotesis tersimpan.'); onChanged() } catch (e: any) { setMsg(e.message) }
  }
  async function runAll() {
    setBusy(true); setMsg('')
    try {
      for (const v of runnable) await api.startRun({ kind: 'variant', ref: v.id, ...opts })
      onChanged(); nav('/app/runs')
    } catch (e: any) { setMsg(e.message) } finally { setBusy(false) }
  }

  return (
    <div className="card stack">
      <div className="row" style={{ justifyContent: 'space-between' }}>
        <div className="row"><Chip tone="green" mono>{a.id}</Chip><h3 style={{ margin: 0 }}>{a.name}</h3></div>
        <div className="row"><Chip>base {a.base}</Chip><Chip tone="blue" mono>variabel: {a.variable}</Chip></div>
      </div>
      <div className="small muted">Diukur: {a.measures}</div>

      <label className="field">
        <span className="row" style={{ justifyContent: 'space-between' }}>
          <span>Hipotesis (ditulis sebelum dijalankan)</span>
          {a.hypothesis.locked ? <Chip tone="warn"><Lock size={11} /> terkunci</Chip> : a.hypothesis.is_default ? <Chip>draf default</Chip> : <Chip tone="green">tersimpan {a.hypothesis.saved_at?.slice(0, 16).replace('T', ' ')}</Chip>}
        </span>
        <textarea value={text} disabled={a.hypothesis.locked} onChange={(e) => setText(e.target.value)} />
      </label>
      <div className="row">
        <button className="btn btn-light btn-sm" disabled={a.hypothesis.locked || (!dirty && !a.hypothesis.is_default)} onClick={save}><Save size={13} /> Simpan hipotesis</button>
        {!a.hypothesis.locked && a.hypothesis.is_default && <span className="small muted">Simpan (atau sunting) hipotesis agar tercatat bertanggal sebelum run pertama.</span>}
      </div>

      <table className="table">
        <thead><tr><th>Varian</th><th>Status</th><th>Doc R@10</th><th>Chunk R@10</th><th>Chunk nDCG@10</th><th>Latensi</th><th></th></tr></thead>
        <tbody>
          {latestByVariant.map(({ variant: v, run }) => {
            const o = run?.summary?.overall
            const st = run?.state?.status
            return (
              <tr key={v.id}>
                <td><b>{v.label}</b><div className="mono muted">{v.id}</div></td>
                <td>
                  {v.issues.length ? <Chip tone="warn">{v.issues[0]}</Chip>
                    : st ? <Chip tone={st === 'completed' ? 'green' : st === 'failed' ? 'bad' : 'blue'}>{st}{run?.manifest.demo ? ' · demo' : ''}</Chip>
                    : <Chip>siap</Chip>}
                </td>
                <td className="mono">{o ? pct(o['doc_recall@10']?.mean) : '—'}</td>
                <td className="mono">{o ? pct(o['chunk_recall@10']?.mean) : '—'}</td>
                <td className="mono">{o ? num(o['chunk_ndcg@10']?.mean) : '—'}</td>
                <td className="mono">{o?.latency_mean_ms?.mean != null ? `${o.latency_mean_ms.mean.toFixed(0)} ms` : '—'}</td>
                <td>{run && <Link to={`/app/runs/${run.manifest.run_id}`} className="btn btn-ghost btn-sm">Detail</Link>}</td>
              </tr>
            )
          })}
        </tbody>
      </table>
      {hasResults && (
        <div className="stack" style={{ gap: 6, paddingTop: 6 }}>
          <div className="row" style={{ justifyContent: 'space-between' }}>
            <span className="small muted">Perbandingan {a.id} (run terbaru per varian)</span>
            <select style={{ width: 220 }} value={metric} onChange={(e) => setMetric(e.target.value as any)}>
              <option value="doc_recall@10">Doc Recall@10</option>
              <option value="chunk_recall@10">Chunk Recall@10</option>
              <option value="chunk_ndcg@10">Chunk nDCG@10</option>
              <option value="passage_recall">Passage Recall (konteks)</option>
              <option value="macro_f1">Macro-F1 Verdict</option>
              <option value="groundedness">Groundedness</option>
              <option value="unsupported_claim_rate">Unsupported Claims</option>
              <option value="tool_correctness">Tool Correctness (B6/A5)</option>
              <option value="context_tokens_used">Panjang Konteks (token)</option>
              <option value="latency_mean_ms">Latensi rata-rata (ms)</option>
            </select>
          </div>
          {latestByVariant.map(({ variant: v, run }) => {
            const stat = run?.summary?.overall?.[metric]
            const val = stat?.mean ?? 0
            return (
              <div className="bar-row" key={v.id}>
                <span><b>{v.label}</b></span>
                <div className="bar"><div style={{ width: `${(val / maxVal) * 100}%` }} /></div>
                <span className="mono">{metric === 'latency_mean_ms' ? `${val.toFixed(0)} ms` : metric === 'context_tokens_used' ? `${val.toFixed(0)} tok` : (metric === 'chunk_ndcg@10' || metric === 'macro_f1') ? num(stat?.mean) : pct(stat?.mean)}</span>
              </div>
            )
          })}
        </div>
      )}
      <div className="row">
        <button className="btn btn-dark btn-sm" disabled={busy || !runnable.length} onClick={() => { if (a.hypothesis.is_default && !a.hypothesis.locked) { setOpen(true) } else runAll() }}><Play size={13} /> Jalankan {runnable.length} varian</button>
        {open && (
          <>
            <Banner tone="warn">Hipotesis masih draf default (belum disimpan). Menjalankan akan mengunci hipotesis ini apa adanya.</Banner>
            <button className="btn btn-light btn-sm" onClick={async () => { await save().catch(() => {}); setOpen(false); runAll() }}>Simpan & jalankan</button>
          </>
        )}
      </div>
      {msg && <Banner tone="info">{msg}</Banner>}
    </div>
  )
}

export default function Ablations() {
  const [catalog, setCatalog] = useState<Catalog | null>(null)
  const [runs, setRuns] = useState<Run[]>([])
  const [opts, setOpts] = useRunOpts()
  const load = () => { api.catalog().then(setCatalog); api.runs().then(setRuns).catch(() => {}) }
  useEffect(() => { load() }, [])
  const active = runs.some((r) => ['queued', 'running'].includes(r.state.status))
  useEffect(() => {
    if (!active) return
    const t = setInterval(() => api.runs().then(setRuns).catch(() => {}), 2500)
    return () => clearInterval(t)
  }, [active])
  if (!catalog) return <div className="empty">Memuat…</div>
  return (
    <>
      <PageHead title="Ablation & Hipotesis" desc="A1–A7: satu variabel utama berubah per percobaan, dev dipakai memilih konfigurasi. Hipotesis ditulis sebelum menjalankan dan terkunci setelah run pertama." />
      <div className="card" style={{ marginBottom: 18 }}>
        <h3>Pengaturan run untuk semua ablation</h3>
        <div className="hint">Berlaku saat menekan “Jalankan varian” di kartu mana pun.</div>
        <RunOptions value={opts} onChange={setOpts} />
      </div>
      <div className="stack">{catalog.ablations.map((a) => <AblationCard key={a.id} a={a} opts={opts} runs={runs} onChanged={load} />)}</div>
    </>
  )
}
