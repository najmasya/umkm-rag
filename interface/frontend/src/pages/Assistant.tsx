import { useEffect, useMemo, useRef, useState } from 'react'
import { useOutletContext } from 'react-router-dom'
import { Bot, Send, Loader2, ShieldAlert } from 'lucide-react'
import { api, Catalog, VerifyResult } from '../api'
import { Banner, Chip, PageHead, SpecFlags, VerdictBadge } from '../components/ui'

interface Msg {
  role: 'user' | 'ai'
  text: string
  result?: VerifyResult
  error?: boolean
}

const SAMPLES = [
  'Wajib Pajak orang pribadi UMKM tidak dikenai PPh final atas peredaran bruto sampai Rp500 juta setahun.',
  'Produk pangan olahan rumah tangga wajib memiliki sertifikat halal sebelum dijual.',
  'Ajukan izin PIRT saya sekarang.',
  'Berapa tarif royalti ekspor konsentrat nikel?',
]
const DOMAINS = ['', 'pajak', 'legalitas', 'ketenagakerjaan', 'pembiayaan', 'bpom', 'ekspor', 'halal', 'administrasi', 'pangan']

export default function Assistant() {
  const { health } = useOutletContext<{ health: any }>()
  const [catalog, setCatalog] = useState<Catalog | null>(null)
  const [configId, setConfigId] = useState('B3')
  const [parent, setParent] = useState<'B4' | 'B5'>('B4')
  const [b1Prompt, setB1Prompt] = useState<'structured' | 'structured_fewshot'>('structured')
  const [asOf, setAsOf] = useState(new Date().toISOString().slice(0, 10))
  const [runMode, setRunMode] = useState<'live' | 'demo'>('live')
  const [domain, setDomain] = useState('')
  const [profileOn, setProfileOn] = useState(false)
  const [profile, setProfile] = useState({ jenis_produk: 'Sambal kemasan', skala: 'mikro', metode_produksi: 'produksi sendiri', nib: 'belum ada', halal: 'belum ada', izin_produk: 'belum diketahui' })
  const [msgs, setMsgs] = useState<Msg[]>([])
  const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false)
  const [active, setActive] = useState<VerifyResult | null>(null)
  const end = useRef<HTMLDivElement>(null)

  useEffect(() => { api.catalog().then(setCatalog) }, [])
  useEffect(() => { end.current?.scrollIntoView({ behavior: 'smooth' }) }, [msgs, busy])

  const cfg = useMemo(() => catalog?.configs.find((c) => c.id === configId), [catalog, configId])

  async function send(text = input) {
    const claim = text.trim()
    if (!claim || busy) return
    setInput('')
    setMsgs((m) => [...m, { role: 'user', text: claim }])
    setBusy(true)
    try {
      const res = await api.chat({
        claim, as_of: asOf, config_id: configId, parent: configId === 'B6' ? parent : null,
        overrides: configId === 'B1' ? { prompt: b1Prompt } : {},
        run_mode: runMode, profile: profileOn ? profile : null, filters: domain ? { domain } : null,
      })
      setMsgs((m) => [...m, { role: 'ai', text: res.reply, result: res.result }])
      setActive(res.result)
    } catch (e: any) {
      setMsgs((m) => [...m, { role: 'ai', text: e.message, error: true }])
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <PageHead title="UMKM Assistant" desc="Periksa klaim atau pertanyaan regulasi. Setiap jawaban mengikuti kontrak output yang sama untuk B0–B6, sehingga konfigurasi dapat dibandingkan secara adil." />
      {health && !health.live_ready && !health.error && (
        <div style={{ marginBottom: 14 }}>
          <Banner tone="warn">
            <ShieldAlert size={16} />
            <span>Qdrant/Ollama belum siap, jadi mode <b>auto</b> memakai <b>demo</b> (BM25 nyata + generator heuristik). Hasil demo <b>tidak boleh</b> dilaporkan sebagai hasil eksperimen. Jalankan <span className="mono">docker compose up -d qdrant ollama</span> untuk mode live.</span>
          </Banner>
        </div>
      )}
      <div className="chat-layout">
        <div className="card chat">
          <div className="messages">
            {msgs.length === 0 && (
              <div className="empty">
                <Bot size={28} />
                <p>Tulis klaim atau pertanyaan, mis. “Apakah usaha mikro wajib punya NIB?”</p>
                <div className="row" style={{ justifyContent: 'center' }}>
                  {SAMPLES.map((s) => (
                    <button key={s} className="btn btn-light btn-sm" onClick={() => send(s)} style={{ maxWidth: 320, textAlign: 'left' }}>{s.length > 58 ? s.slice(0, 58) + '…' : s}</button>
                  ))}
                </div>
              </div>
            )}
            {msgs.map((m, i) =>
              m.role === 'user' ? (
                <div className="msg-user" key={i}>{m.text}</div>
              ) : (
                <div className="msg-ai" key={i}>
                  <div className="av"><Bot size={15} /></div>
                  <div className="body">
                    {m.error ? <Banner tone="bad">{m.text}</Banner> : m.result && (
                      <>
                        <div className="row">
                          <VerdictBadge verdict={m.result.contract.final_verdict} />
                          <Chip mono>{m.result.config_id}</Chip>
                          <Chip tone={m.result.demo ? 'warn' : 'green'}>{m.result.mode}</Chip>
                          <Chip>as_of {m.result.contract.as_of}</Chip>
                          <Chip>{Math.round(m.result.usage.latency_ms)} ms</Chip>
                          <button className="btn btn-ghost btn-sm" onClick={() => setActive(m.result!)}>Lihat trace</button>
                        </div>
                        {m.result.contract.atomic_claims.map((c) => (
                          <div className="claim-card" key={c.id}>
                            <div className="head"><span>{c.text}</span><VerdictBadge verdict={c.verdict} /></div>
                            {c.rationale && <div className="small muted">{c.rationale}</div>}
                            <div className="evidence">
                              {c.evidence_for.map((e) => <Chip key={e.passage_id} tone="green" mono>+ {e.label} {e.passage_id}</Chip>)}
                              {c.evidence_against.map((e) => <Chip key={e.passage_id} tone="bad" mono>− {e.label} {e.passage_id}</Chip>)}
                            </div>
                          </div>
                        ))}
                        {m.result.contract.abstain_reason && <Banner tone="warn">Abstain: {m.result.contract.abstain_reason}</Banner>}
                        {m.result.contract.clarification_needed && <Banner tone="info">Klarifikasi: {JSON.stringify(m.result.contract.clarification_needed)}</Banner>}
                        {m.result.contract.verification_flags.length > 0 && (
                          <div className="row" style={{ gap: 6 }}>{m.result.contract.verification_flags.map((f) => <Chip key={f} tone="warn" mono>{f}</Chip>)}</div>
                        )}
                        {m.result.fallbacks.length > 0 && <div className="small muted">Fallback: {m.result.fallbacks.join(' · ')}</div>}
                      </>
                    )}
                  </div>
                </div>
              ),
            )}
            {busy && <div className="msg-ai"><div className="av"><Loader2 size={15} className="spin" /></div><div className="muted" style={{ paddingTop: 6 }}>Memverifikasi klaim dengan {configId}…</div></div>}
            <div ref={end} />
          </div>
          <div className="composer">
            <textarea value={input} onChange={(e) => setInput(e.target.value)} placeholder="Tanyakan tentang usaha Anda…" onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send() } }} />
            <button className="btn btn-dark" disabled={busy || !input.trim()} onClick={() => send()}><Send size={14} /> Kirim</button>
          </div>
          <div className="small muted" style={{ marginTop: 10 }}>Hasil bukan keputusan resmi instansi (OSS/BPOM/BPJPH/DJP). Profil usaha hanya konteks, bukan bukti regulasi.</div>
        </div>

        <div className="stack">
          <div className="card stack">
            <h3>Konfigurasi</h3>
            <label className="field">Konfigurasi
              <select value={configId} onChange={(e) => setConfigId(e.target.value)}>
                {catalog?.configs.map((c) => <option key={c.id} value={c.id}>{c.id} — {c.name}</option>)}
              </select>
            </label>
            {cfg && <><div className="small muted">{cfg.summary}</div><SpecFlags spec={cfg.id === 'B1' ? { ...cfg.spec, prompt: b1Prompt } : cfg.spec} />{cfg.issues.map((i) => <Banner key={i} tone="warn">{i}</Banner>)}</>}
            {configId === 'B1' && (
              <label className="field">Prompt B1
                <select value={b1Prompt} onChange={(e) => setB1Prompt(e.target.value as 'structured' | 'structured_fewshot')}>
                  <option value="structured">Prompt 1 — Structured (1-shot default)</option>
                  <option value="structured_fewshot">Prompt 2 — Few-shot (3 contoh train)</option>
                </select>
              </label>
            )}
            {configId === 'B6' && (
              <label className="field">Parent B6
                <select value={parent} onChange={(e) => setParent(e.target.value as 'B4' | 'B5')}><option value="B4">B4</option><option value="B5">B5 (LoRA)</option></select>
              </label>
            )}
            <div className="grid-2">
              <label className="field">as_of<input type="date" value={asOf} onChange={(e) => setAsOf(e.target.value)} /></label>
              <label className="field">Mode
                <select value={runMode} onChange={(e) => setRunMode(e.target.value as any)}><option value="live">live</option><option value="demo">demo</option></select>
              </label>
            </div>
            <label className="field">Filter domain
              <select value={domain} onChange={(e) => setDomain(e.target.value)}>{DOMAINS.map((d) => <option key={d} value={d}>{d || 'semua domain'}</option>)}</select>
            </label>
            <label className="row small" style={{ gap: 8 }}><input type="checkbox" style={{ width: 'auto' }} checked={profileOn} onChange={(e) => setProfileOn(e.target.checked)} /> Sertakan profil usaha (data sintetis)</label>
            {profileOn && Object.entries(profile).map(([k, v]) => (
              <label className="field" key={k}>{k.replace('_', ' ')}<input value={v} onChange={(e) => setProfile({ ...profile, [k]: e.target.value })} /></label>
            ))}
          </div>

          {active && (
            <div className="card">
              <h3>Trace · {active.trace_id}</h3>
              <div className="hint">{active.config_id} · {active.mode} · {active.usage.llm_calls} LLM call · {active.usage.retrieval_calls} retrieval · {active.usage.total_tokens} token</div>
              {active.trace.map((s, i) => (
                <div className="trace-step" key={i}><i /><div><b>{s.step}</b><div className="small muted">{Object.entries(s).filter(([k]) => !['step', 'at_ms', 'duration_ms'].includes(k)).map(([k, v]) => `${k}=${typeof v === 'object' ? JSON.stringify(v) : v}`).join(' · ').slice(0, 220)}</div></div><span className="mono muted">{s.duration_ms} ms</span></div>
              ))}
              {active.tools && (
                <>
                  <div className="nav-group" style={{ padding: '10px 0 4px' }}>Tool calls (budget {active.tools.budget})</div>
                  {active.tools.calls.map((c, i) => (
                    <div className="small" key={i} style={{ marginBottom: 4 }}>
                      <Chip tone={c.ok ? 'green' : 'bad'} mono>{c.tool}</Chip> {c.authorized ? '' : <Chip tone="bad">tidak diotorisasi</Chip>} {c.error && <span className="muted">{c.error}</span>}
                    </div>
                  ))}
                </>
              )}
              {active.context.length > 0 && (
                <>
                  <div className="nav-group" style={{ padding: '10px 0 4px' }}>Konteks retrieval</div>
                  <div className="stack" style={{ gap: 8 }}>
                    {active.context.map((c) => (
                      <div className={`ctx-item ${c.cited ? 'cited' : ''}`} key={c.chunk_id}>
                        <div className="row" style={{ gap: 6 }}><Chip mono>{c.label}</Chip><b className="mono">{c.chunk_id}</b>{c.cited && <Chip tone="green">dikutip</Chip>}</div>
                        <div className="small muted">{c.document_title?.slice(0, 90)} · berlaku {c.effective_date} · {c.status_hukum} · skor {c.score}</div>
                        <div className="small" style={{ marginTop: 4 }}>{c.excerpt.slice(0, 220)}…</div>
                      </div>
                    ))}
                  </div>
                </>
              )}
              <details style={{ marginTop: 12 }}><summary>Kontrak JSON</summary><pre className="json">{JSON.stringify(active.contract, null, 2)}</pre></details>
            </div>
          )}
        </div>
      </div>
    </>
  )
}
