import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Play } from 'lucide-react'
import { api, Catalog, ConfigDef } from '../api'
import { Banner, Chip, PageHead, SpecFlags } from '../components/ui'
import { RunOptions, useRunOpts } from '../components/RunOptions'

export default function Experiments() {
  const nav = useNavigate()
  const [catalog, setCatalog] = useState<Catalog | null>(null)
  const [sel, setSel] = useState<string>('B3')
  const [parent, setParent] = useState<'B4' | 'B5'>('B4')
  const [b1Prompt, setB1Prompt] = useState<'structured' | 'structured_fewshot'>('structured')
  const [opts, setOpts] = useRunOpts()
  const [err, setErr] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => { api.catalog().then(setCatalog) }, [])
  if (!catalog) return <div className="empty">Memuat katalog…</div>
  const cfg = catalog.configs.find((c) => c.id === sel) as ConfigDef
  const parentCfg = cfg.parent ? catalog.configs.find((c) => c.id === cfg.parent) : null

  async function start(ids: string[]) {
    setBusy(true); setErr('')
    try {
      let last = ''
      for (const id of ids) {
        const m = await api.startRun({
          kind: 'config', ref: id, parent: id === 'B6' ? parent : null,
          overrides: id === 'B1' ? { prompt: b1Prompt } : {}, ...opts,
        })
        last = m.run_id
      }
      nav(ids.length === 1 ? `/app/runs/${last}` : '/app/runs')
    } catch (e: any) { setErr(e.message) } finally { setBusy(false) }
  }

  const runnable = catalog.configs.filter((c) => c.issues.length === 0).map((c) => c.id)

  return (
    <>
      <PageHead title="Konfigurasi B0–B6" desc="Tujuh konfigurasi pembanding. Base generator sama untuk B0–B5; B6 dibandingkan dengan parent identik (B4 atau B5) yang dipilih dari hasil dev, bukan test.">
        <button className="btn btn-dark" disabled={busy || !runnable.length} onClick={() => start(runnable)}><Play size={14} /> Jalankan semua yang tersedia ({runnable.length})</button>
      </PageHead>

      <div className="flow" style={{ marginBottom: 18 }}>
        {catalog.configs.map((c) => (
          <div className="flow-node" key={c.id}>
            <button className={`cfg-card ${sel === c.id ? 'sel' : ''}`} onClick={() => setSel(c.id)}>
              <div className="row" style={{ justifyContent: 'space-between' }}>
                <Chip tone="green" mono>{c.id}</Chip>
                {c.issues.length > 0 && <Chip tone="warn">perlu setup</Chip>}
              </div>
              <h4 style={{ fontSize: 13, margin: '8px 0 4px' }}>{c.name}</h4>
              <div className="small muted">{c.summary}</div>
            </button>
          </div>
        ))}
      </div>

      <div className="grid-2" style={{ alignItems: 'start' }}>
        <div className="card stack">
          <div>
            <div className="row" style={{ justifyContent: 'space-between' }}>
              <h3>{cfg.id} · {cfg.name}</h3>
              <Chip>{cfg.tier}</Chip>
            </div>
            <div className="hint">{cfg.summary}</div>
          </div>
          <dl className="kv">
            <dt>Pembeda</dt><dd>{cfg.differs}</dd>
            <dt>Yang diukur</dt><dd>{cfg.measures}</dd>
            <dt>Parent pembanding</dt><dd>{cfg.id === 'B6' ? `${parent} (dipilih dari dev)` : cfg.parent ?? '— (baseline)'}</dd>
            <dt>Spec efektif</dt><dd><SpecFlags spec={
              cfg.id === 'B6' && parent === 'B5'
                ? { ...cfg.spec, adapter: true }
                : (cfg.id === 'B1' ? { ...cfg.spec, prompt: b1Prompt } : cfg.spec)
            } /></dd>
          </dl>
          {cfg.id === 'B1' && (
            <label className="field">Prompt B1
              <select value={b1Prompt} onChange={(e) => setB1Prompt(e.target.value as 'structured' | 'structured_fewshot')}>
                <option value="structured">Prompt 1 — Structured (1-shot default)</option>
                <option value="structured_fewshot">Prompt 2 — Few-shot (3 contoh train)</option>
              </select>
            </label>
          )}
          {cfg.id === 'B6' && (
            <label className="field">Parent B6 (pilih berdasarkan dev)
              <select value={parent} onChange={(e) => setParent(e.target.value as any)}><option value="B4">B4</option><option value="B5">B5 (LoRA)</option></select>
            </label>
          )}
          {cfg.issues.map((i) => <Banner key={i} tone="warn">{i}</Banner>)}
          {parentCfg && (
            <div className="small muted">
              Delta terhadap {parentCfg.id}: {Object.entries(cfg.spec).filter(([k, v]) => (parentCfg.spec as any)[k] !== v).map(([k, v]) => `${k}: ${(parentCfg.spec as any)[k]} → ${v}`).join(', ') || 'tidak ada'}
            </div>
          )}
        </div>

        <div className="card stack">
          <div><h3>Jalankan eksperimen</h3><div className="hint">Setiap run menyimpan manifest (versi model/prompt/index, seed, hash split), raw output per item, dan ringkasan mean ± std antar-repeat.</div></div>
          <RunOptions value={opts} onChange={setOpts} />
          {err && <Banner tone="bad">{err}</Banner>}
          <div className="row">
            <button className="btn btn-dark" disabled={busy || cfg.issues.length > 0} onClick={() => start([cfg.id])}><Play size={14} /> Jalankan {cfg.id}</button>
            <Link to="/app/runs" className="btn btn-ghost">Lihat semua run</Link>
          </div>
          {opts.stage === 'retrieval' && cfg.spec.retrieval === 'none' && <div className="small muted">{cfg.id} tidak memakai retrieval: gunakan tahap <b>full</b> untuk menilai verdict.</div>}
        </div>
      </div>
    </>
  )
}
