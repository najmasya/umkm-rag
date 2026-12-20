import { useEffect, useMemo, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { Square, ArrowLeft } from 'lucide-react'
import { api, MetricStat, Run, pct, num } from '../api'
import { Banner, Chip, PageHead } from '../components/ui'

const METRICS: { key: string; label: string; kind: 'pct' | 'num' | 'ms' | 'int'; better: 'high' | 'low' | '' }[] = [
  { key: 'doc_recall@5', label: 'Doc Recall@5', kind: 'pct', better: 'high' },
  { key: 'doc_recall@10', label: 'Doc Recall@10', kind: 'pct', better: 'high' },
  { key: 'doc_ndcg@10', label: 'Doc nDCG@10', kind: 'num', better: 'high' },
  { key: 'doc_mrr@10', label: 'Doc MRR@10', kind: 'num', better: 'high' },
  { key: 'chunk_recall@5', label: 'Chunk Recall@5', kind: 'pct', better: 'high' },
  { key: 'chunk_recall@10', label: 'Chunk Recall@10', kind: 'pct', better: 'high' },
  { key: 'chunk_ndcg@10', label: 'Chunk nDCG@10', kind: 'num', better: 'high' },
  { key: 'chunk_mrr@10', label: 'Chunk MRR@10', kind: 'num', better: 'high' },
  { key: 'evidence_recall', label: 'Evidence recall (doc)', kind: 'pct', better: 'high' },
  { key: 'passage_recall', label: 'Passage recall (chunk)', kind: 'pct', better: 'high' },
  { key: 'citation_precision', label: 'Citation precision', kind: 'pct', better: 'high' },
  { key: 'macro_f1', label: 'Macro-F1 verdict', kind: 'num', better: 'high' },
  { key: 'verdict_correct', label: 'Verdict accuracy', kind: 'pct', better: 'high' },
  { key: 'groundedness', label: 'Groundedness', kind: 'pct', better: 'high' },
  { key: 'false_confident', label: 'False confident verdict', kind: 'pct', better: 'low' },
  { key: 'false_refusal', label: 'False refusal', kind: 'pct', better: 'low' },
  { key: 'unsupported_claim_rate', label: 'Unsupported claims', kind: 'pct', better: 'low' },
  { key: 'abstained', label: 'Abstain rate', kind: 'pct', better: '' },
  { key: 'contract_parse_failed', label: 'Kontrak gagal parse', kind: 'pct', better: 'low' },
  { key: 'tool_correctness', label: 'Tool correctness', kind: 'pct', better: 'high' },
  { key: 'unsafe_call_rate', label: 'Unsafe call rate', kind: 'pct', better: 'low' },
  { key: 'budget_overrun', label: 'Budget overrun', kind: 'pct', better: 'low' },
  { key: 'latency_mean_ms', label: 'Latensi rata-rata (ms)', kind: 'ms', better: 'low' },
  { key: 'latency_p95_ms', label: 'Latensi p95 (ms)', kind: 'ms', better: 'low' },
  { key: 'total_tokens', label: 'Token LLM / item', kind: 'int', better: 'low' },
  { key: 'context_tokens_used', label: 'Panjang konteks (token)', kind: 'int', better: '' },
  { key: 'cost_tokens_per_f1', label: 'Biaya (token / Macro-F1)', kind: 'int', better: 'low' },
  { key: 'index_chunks', label: 'Ukuran index (chunk)', kind: 'int', better: '' },
  { key: 'index_size_mb', label: 'Ukuran index (MB)', kind: 'num', better: '' },
  { key: 'retries', label: 'Retry / item', kind: 'num', better: 'low' },
]

const fmt = (kind: string, v: number | null | undefined) =>
  kind === 'pct' ? pct(v) : kind === 'ms' || kind === 'int' ? (v == null ? '—' : v.toFixed(0)) : num(v)

function Stat({ kind, s }: { kind: string; s?: MetricStat }) {
  if (!s || s.mean == null) return <span className="muted">—</span>
  return (
    <span>
      {fmt(kind, s.mean)}
      {s.std != null && s.std > 0 && <span className="muted small"> ± {kind === 'pct' ? (s.std * 100).toFixed(1) : s.std.toFixed(kind === 'num' ? 3 : 0)}</span>}
    </span>
  )
}

const statusTone = (s: string) => (s === 'completed' ? 'green' : s === 'failed' || s === 'interrupted' ? 'bad' : s === 'cancelled' ? 'warn' : 'blue')

function RunList({ runs, onOpen }: { runs: Run[]; onOpen: (id: string) => void }) {
  const [picked, setPicked] = useState<string[]>([])
  const [metric, setMetric] = useState('doc_recall@10')
  const done = runs.filter((r) => r.summary)
  const m = METRICS.find((x) => x.key === metric)!
  const chosen = done.filter((r) => picked.includes(r.manifest.run_id))
  const values = chosen.map((r) => r.summary!.overall[metric])
  const max = Math.max(0.0001, ...values.map((v) => (v?.mean ?? 0) + (v?.std ?? 0)))
  const toggle = (id: string) => setPicked((p) => (p.includes(id) ? p.filter((x) => x !== id) : [...p, id]))
  const delta = chosen.length === 2 && values[0]?.mean != null && values[1]?.mean != null ? values[1]!.mean! - values[0]!.mean! : null
  const noise = chosen.length === 2 ? Math.max(values[0]?.std ?? 0, values[1]?.std ?? 0) : 0

  return (
    <div className="stack">
      <div className="card" style={{ padding: 0, overflow: 'auto' }}>
        <table className="table">
          <thead><tr><th></th><th>Run</th><th>Konfigurasi</th><th>Split · tahap</th><th>Repeat</th><th>Mode</th><th>Status</th><th>Doc R@10</th><th>Chunk R@10</th><th>Latensi</th></tr></thead>
          <tbody>
            {runs.length === 0 && <tr><td colSpan={10}><div className="empty">Belum ada run. Mulai dari halaman Konfigurasi atau Ablation.</div></td></tr>}
            {runs.map((r) => {
              const mf = r.manifest, o = r.summary?.overall
              return (
                <tr key={mf.run_id} className="clickable" onClick={() => onOpen(mf.run_id)}>
                  <td onClick={(e) => e.stopPropagation()}><input type="checkbox" style={{ width: 'auto' }} disabled={!r.summary} checked={picked.includes(mf.run_id)} onChange={() => toggle(mf.run_id)} /></td>
                  <td><b>{mf.label}</b><div className="mono muted">{mf.run_id}</div></td>
                  <td><Chip tone="green" mono>{mf.variant_id ?? mf.config_id}</Chip></td>
                  <td>{mf.split} · {mf.stage} · n={mf.n_instances}</td>
                  <td>{mf.repeats}× </td>
                  <td>{mf.demo ? <Chip tone="warn">demo</Chip> : <Chip tone="green">live</Chip>}</td>
                  <td>
                    <Chip tone={statusTone(r.state.status)}>{r.state.status}</Chip>
                    {(r.state.status === 'running' || r.state.status === 'queued') && <div className="progress" style={{ marginTop: 6 }}><div style={{ width: `${(100 * r.state.done) / Math.max(1, r.state.total)}%` }} /></div>}
                  </td>
                  <td><Stat kind="pct" s={o?.['doc_recall@10']} /></td>
                  <td><Stat kind="pct" s={o?.['chunk_recall@10']} /></td>
                  <td><Stat kind="ms" s={o?.latency_mean_ms} /> <span className="muted small">ms</span></td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>

      <div className="card stack">
        <div className="row" style={{ justifyContent: 'space-between' }}>
          <div><h3>Bandingkan run</h3><div className="hint">Centang run selesai; batang = mean, garis = +std antar-repeat.</div></div>
          <select style={{ width: 240 }} value={metric} onChange={(e) => setMetric(e.target.value)}>{METRICS.map((x) => <option key={x.key} value={x.key}>{x.label}</option>)}</select>
        </div>
        {chosen.length === 0 && <div className="empty">Pilih satu atau lebih run di tabel.</div>}
        {chosen.map((r, i) => {
          const v = values[i]
          return (
            <div className="bar-row" key={r.manifest.run_id}>
              <span><b>{r.manifest.variant_id ?? r.manifest.config_id}</b> <span className="muted small">{r.manifest.split}/{r.manifest.stage}</span></span>
              <div className="bar"><div style={{ width: `${((v?.mean ?? 0) / max) * 100}%` }} />{v?.std ? <i style={{ left: `${(((v.mean ?? 0) + v.std) / max) * 100}%` }} /> : null}</div>
              <span className="mono"><Stat kind={m.kind} s={v} /></span>
            </div>
          )
        })}
        {delta !== null && (
          <Banner tone={Math.abs(delta) > noise && noise >= 0 ? 'ok' : 'warn'}>
            Δ = {fmt(m.kind, delta)} ({chosen[1].manifest.variant_id ?? chosen[1].manifest.config_id} − {chosen[0].manifest.variant_id ?? chosen[0].manifest.config_id}); std antar-run terbesar = {m.kind === 'pct' ? (noise * 100).toFixed(1) + ' pt' : noise.toFixed(3)}.{' '}
            {Math.abs(delta) > noise ? (chosen.every((c) => c.manifest.repeats >= 3) ? 'Selisih melampaui varians antar-run.' : 'Selisih melampaui std, tetapi repeat < 3 sehingga belum boleh diklaim.') : 'Selisih ≤ varians antar-run: tidak boleh diklaim “lebih baik”.'}
          </Banner>
        )}
        {chosen.some((c) => c.manifest.demo) && <Banner tone="warn">Termasuk run demo: tidak valid untuk pelaporan.</Banner>}
      </div>
    </div>
  )
}

function RunDetail({ run }: { run: Run }) {
  const mf = run.manifest
  const [items, setItems] = useState<any[]>([])
  const [slice, setSlice] = useState('doc_recall@10')
  const [repeat, setRepeat] = useState(0)
  useEffect(() => { api.runItems(mf.run_id, repeat, 0, 200).then((r) => setItems(r.items)) }, [mf.run_id, repeat, run.state.done])
  const s = run.summary
  const cancel = () => api.cancelRun(mf.run_id)
  const m = METRICS.find((x) => x.key === slice)!
  const lock = mf.split_hashes as any
  const present = useMemo(() => METRICS.filter((x) => s?.overall[x.key] && s.overall[x.key].mean != null), [s])

  return (
    <div className="stack">
      <div className="card stack">
        <div className="row" style={{ justifyContent: 'space-between' }}>
          <div className="row"><h3 style={{ margin: 0 }}>{mf.label}</h3><Chip tone={statusTone(run.state.status)}>{run.state.status}</Chip>{mf.demo ? <Chip tone="warn">demo · tidak valid untuk pelaporan</Chip> : <Chip tone="green">live</Chip>}</div>
          {(run.state.status === 'running' || run.state.status === 'queued') && <button className="btn btn-light btn-sm" onClick={cancel}><Square size={12} /> Batalkan</button>}
        </div>
        {(run.state.status === 'running' || run.state.status === 'queued') && <div><div className="progress"><div style={{ width: `${(100 * run.state.done) / Math.max(1, run.state.total)}%` }} /></div><div className="small muted" style={{ marginTop: 4 }}>{run.state.done}/{run.state.total} item</div></div>}
        {run.state.error && <Banner tone="bad">{run.state.error}</Banner>}
        <dl className="kv">
          <dt>run_id</dt><dd className="mono">{mf.run_id}</dd>
          <dt>Spec</dt><dd className="mono">{JSON.stringify(mf.spec)}</dd>
          <dt>Split</dt><dd>{mf.split} · {mf.n_instances} instance · {mf.repeats} repeat · seed {mf.seeds.join(', ')} · tahap {mf.stage}</dd>
          <dt>Hash split</dt><dd className="mono">{lock?.train?.sha256 ? `train ${lock.train.sha256.slice(0, 12)}… · ` : ''}dev {lock?.dev?.sha256?.slice(0, 12)}… · test {lock?.test?.sha256?.slice(0, 12)}… · {mf.split_locked ? 'test LOCKED' : 'test belum di-lock'}</dd>
          <dt>Model/index</dt><dd className="mono">{String((mf.versions as any).generator)} · {String((mf.versions as any).embedding)} · adapter {String((mf.versions as any).adapter ?? '—')} · snapshot {String((mf.versions as any).corpus_snapshot)}</dd>
          <dt>Prompt registry</dt><dd className="mono">{Object.entries(mf.prompt_registry).map(([k, v]) => `${k}@${v.version}:${v.sha256.slice(0, 8)}`).join(' · ')}</dd>
          {mf.note && <><dt>Catatan</dt><dd>{mf.note}</dd></>}
        </dl>
      </div>

      {s && (
        <div className="card stack">
          <div><h3>Ringkasan (mean ± std, {s.repeats} repeat)</h3><div className="hint">Retrieval deterministik memberi std 0; varians bermakna baru muncul pada tahap full (sampling/generator).</div></div>
          <table className="table">
            <thead><tr><th>Metrik</th><th>Mean ± std</th><th>Per repeat</th></tr></thead>
            <tbody>{present.map((x) => (
              <tr key={x.key}><td>{x.label}</td><td><b><Stat kind={x.kind} s={s.overall[x.key]} /></b></td><td className="mono muted">{s.overall[x.key].values.map((v) => fmt(x.kind, v)).join(' · ')}</td></tr>
            ))}</tbody>
          </table>
          {s.overall.macro_f1 == null && mf.stage === 'full' && <div className="small muted">Macro-F1 memerlukan label gold verdict; benchmark saat ini hanya punya label unanswerable → NOT_ENOUGH_EVIDENCE.</div>}

          <div className="row" style={{ justifyContent: 'space-between', marginTop: 8 }}>
            <h3 style={{ margin: 0 }}>Per slice</h3>
            <select style={{ width: 240 }} value={slice} onChange={(e) => setSlice(e.target.value)}>{present.map((x) => <option key={x.key} value={x.key}>{x.label}</option>)}</select>
          </div>
          <table className="table">
            <thead><tr><th>Slice</th><th>n</th><th>{m.label}</th></tr></thead>
            <tbody>{Object.entries(s.by_slice).map(([name, stats]) => (
              <tr key={name}><td>{name}</td><td>{stats.n?.mean}</td><td><Stat kind={m.kind} s={stats[slice]} /></td></tr>
            ))}</tbody>
          </table>
        </div>
      )}

      <div className="card stack">
        <div className="row" style={{ justifyContent: 'space-between' }}>
          <h3 style={{ margin: 0 }}>Raw output per item</h3>
          <div className="row"><span className="small muted">Repeat</span><select style={{ width: 80 }} value={repeat} onChange={(e) => setRepeat(Number(e.target.value))}>{Array.from({ length: mf.repeats }, (_, i) => <option key={i} value={i}>{i + 1}</option>)}</select></div>
        </div>
        <div style={{ overflow: 'auto', maxHeight: 460 }}>
          <table className="table">
            <thead><tr><th>ID</th><th>Slice</th><th>Verdict</th><th>Doc R@10</th><th>Chunk R@10</th><th>Top retrieved chunks</th><th>ms</th><th>Flag</th></tr></thead>
            <tbody>{items.map((it) => (
              <tr key={it.instance_id}>
                <td className="mono">{it.instance_id}</td><td>{it.slice}</td>
                <td>{it.error ? <Chip tone="bad">error</Chip> : mf.stage === 'full' ? it.verdict : <span className="muted">—</span>}</td>
                <td>{it.metrics?.['doc_recall@10'] != null ? pct(it.metrics['doc_recall@10'], 0) : <span className="muted">n/a</span>}</td>
                <td>{it.metrics?.['chunk_recall@10'] != null ? pct(it.metrics['chunk_recall@10'], 0) : <span className="muted">n/a</span>}</td>
                <td className="mono small">{(it.retrieved_chunk_ids ?? []).slice(0, 3).join(', ')}</td>
                <td className="mono">{Math.round(it.usage?.latency_ms ?? 0)}</td>
                <td>{(it.flags ?? []).filter((f: string) => f !== 'retrieval_only').map((f: string) => <Chip key={f} tone="warn" mono>{f}</Chip>)}{it.error && <span className="small">{it.error}</span>}</td>
              </tr>
            ))}</tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default function Runs() {
  const { runId } = useParams()
  const nav = useNavigate()
  const [runs, setRuns] = useState<Run[]>([])
  const [detail, setDetail] = useState<Run | null>(null)
  const active = runs.some((r) => ['queued', 'running'].includes(r.state.status)) || ['queued', 'running'].includes(detail?.state.status ?? '')

  const refresh = () => {
    api.runs().then(setRuns).catch(() => {})
    if (runId) api.run(runId).then(setDetail).catch(() => setDetail(null))
  }
  useEffect(() => { setDetail(null); refresh() }, [runId])
  useEffect(() => {
    if (!active) return
    const t = setInterval(refresh, 2000)
    return () => clearInterval(t)
  }, [active, runId])

  return (
    <>
      <PageHead title={runId ? 'Detail run' : 'Runs & Hasil'} desc={runId ? undefined : 'Semua run tercatat dengan manifest, raw output per item, dan ringkasan mean ± std. Bandingkan run untuk melihat apakah selisih melampaui varians.'}>
        {runId && <button className="btn btn-light" onClick={() => nav('/app/runs')}><ArrowLeft size={14} /> Semua run</button>}
      </PageHead>
      {runId ? (detail ? <RunDetail run={detail} /> : <div className="empty">Memuat run…</div>) : <RunList runs={runs} onOpen={(id) => nav(`/app/runs/${id}`)} />}
    </>
  )
}
