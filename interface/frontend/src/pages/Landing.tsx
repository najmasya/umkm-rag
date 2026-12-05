import { Link } from 'react-router-dom'
import {
  ArrowRight, ArrowUpRight, Bot, FileText, ShieldCheck, ScanSearch, TrendingUp, Landmark, ReceiptText,
  Building2, Users, Globe2, Wheat, Briefcase, LineChart, FlaskConical, Layers,
} from 'lucide-react'
import { Logo } from '../components/ui'

const domains = [
  { icon: ReceiptText, tone: '#dcecf7', c: '#2f6286', title: 'Taxation & Compliance', desc: 'Pahami PPh final, pelaporan, dan kewajiban administrasi pajak UMKM.' },
  { icon: Building2, tone: '#dcecf7', c: '#2f6286', title: 'Business Administration', desc: 'NIB, KBLI, OSS, dan perizinan berusaha berbasis risiko.' },
  { icon: Users, tone: '#e6f0e0', c: '#5b8a4a', title: 'Employment & Labor', desc: 'Upah minimum, hak pekerja, dan ketentuan ketenagakerjaan.' },
  { icon: Landmark, tone: '#fbeadb', c: '#b4693a', title: 'Financing & Credit', desc: 'KUR, pembiayaan usaha, dan peluang pendanaan UMKM.' },
  { icon: Globe2, tone: '#dcecf7', c: '#2f6286', title: 'Export & Import', desc: 'Kepabeanan, ketentuan ekspor, dan perdagangan internasional.' },
  { icon: Wheat, tone: '#e6f0e0', c: '#5b8a4a', title: 'Food, BPOM & Halal', desc: 'SPP-IRT, label pangan, sertifikasi halal untuk produk kemasan.' },
]

const configs = [
  ['B0', 'Direct LLM', 'Zero-shot tanpa retrieval.'],
  ['B1', 'Structured Prompt', 'Few-shot, schema, abstain.'],
  ['B2', 'Naive RAG', 'Dense retrieval + fixed chunk.'],
  ['B3', 'Hybrid RAG', 'BM25 + dense + rerank.'],
  ['B4', 'Adaptive RAG', 'Planner, retry, verifier.'],
  ['B5', 'B4 + LoRA', 'Adapter PEFT, parent sama.'],
  ['B6', 'Guarded Agentic', 'Tool terotorisasi + temporal check.'],
]

const ablations = [
  ['A1', 'Chunking', 'Fixed vs heading-aware vs hierarchical'],
  ['A2', 'Retrieval', 'Dense vs BM25 vs hybrid vs hybrid + rerank'],
  ['A3', 'Verifier', 'Tanpa vs dengan verifier + bounded repair'],
  ['A4', 'Adapter', 'Tanpa vs dengan LoRA/QLoRA pada B4'],
  ['A5', 'Tool calling', 'B6 tanpa vs dengan tool'],
  ['A6', 'Kebijakan retrieval', 'Fixed vs adaptive per slice'],
  ['A7', 'Budget konteks', '2k vs 6k token: kualitas, p95, biaya'],
]

export default function Landing() {
  return (
    <div>
      <section className="hero">
        <nav className="nav">
          <Logo />
          <div className="nav-links">
            <a href="#top">Home</a>
            <a href="#about">About</a>
            <a href="#features">Features</a>
            <a href="#research">Research</a>
            <a href="#research">Documentation</a>
          </div>
          <div className="nav-right">
            <Link to="/app/runs">Sign in</Link>
            <Link to="/app/assistant" className="btn btn-dark btn-sm">
              Try the Assistant <ArrowUpRight size={13} />
            </Link>
          </div>
        </nav>

        <span className="eyebrow" id="top">Built for UMKM. Driven by research.</span>
        <h1>
          Smarter AI for Every <br />
          <em className="accent">UMKM Decision.</em>
        </h1>
        <p className="lead">
          Clarity for your business. Evidence behind every answer. An intelligent assistant for Indonesian
          entrepreneurs, powered by transparent, measurable, research-driven AI.
        </p>
        <div className="hero-cta">
          <Link to="/app/assistant" className="btn btn-dark btn-lg">Explore the Assistant <ArrowUpRight size={14} /></Link>
          <a href="#research" className="btn btn-light btn-lg">Discover Our Research <ArrowRight size={14} /></a>
        </div>
        <div className="hero-note">One assistant. Multiple AI configurations. Measurable intelligence.</div>

        <div className="preview-wrap">
          <div className="float a">
            <div className="ico"><FileText size={14} /></div>
            <div><b>Built on evidence</b><span>Official sources. Clear citations.</span></div>
          </div>
          <div className="float b">
            <div className="ico"><ShieldCheck size={14} /></div>
            <div><b>Research you can measure</b><span>7 configurations. One clear comparison.</span></div>
          </div>
          <div className="preview">
            <div className="preview-side">
              <Logo />
              <div className="group">Workspace</div>
              <div className="item active"><Bot size={13} /> UMKM Assistant</div>
              <div className="item"><FlaskConical size={13} /> Experiments</div>
              <div className="item"><LineChart size={13} /> Analytics</div>
              <div className="group">Recent conversations</div>
              <div className="item">Starting a small business</div>
              <div className="item">Understanding KUR financing</div>
            </div>
            <div className="preview-main">
              <div className="preview-head"><span>Your business. Better informed.</span><span className="pill">Illustrative preview · B3</span></div>
              <div className="bubble-user">Bagaimana cara mengurus NIB untuk usaha kecil saya?</div>
              <div className="bubble-ai">
                <div className="av"><Briefcase size={12} /></div>
                <div>
                  <b>Langkah awal untuk legalitas usaha Anda</b>
                  NIB dapat diurus melalui sistem OSS. Persyaratan bergantung pada jenis usaha dan tingkat risikonya. Berikut panduan resmi sebelum mengajukan.
                  <div><span className="cite">PP 5/2021 · Perizinan Berusaha · [S1]</span></div>
                </div>
              </div>
              <div className="preview-input">Tanyakan tentang usaha Anda…</div>
            </div>
          </div>
        </div>
      </section>

      <section className="section center" id="features">
        <span className="eyebrow plain">From your first permit to your next market</span>
        <h2 style={{ marginTop: 14 }}>Everything UMKM Owners Need,<br />in One Conversation.</h2>
        <p className="sub">Practical guidance across the decisions that matter to your business.</p>
        <div className="grid-6">
          {domains.map((d) => (
            <div className="dcard" key={d.title}>
              <div className="ico" style={{ background: d.tone, color: d.c }}><d.icon size={14} /></div>
              <h4>{d.title}</h4>
              <p>{d.desc}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="band" id="about">
        <div className="section split">
          <div>
            <span className="eyebrow plain">Less uncertainty. More possibility.</span>
            <h2>Every Business Question Deserves a Reliable Answer.</h2>
            <p>
              Regulations change. Procedures feel complicated. Reliable information should not be a privilege. We bring
              business guidance and rigorous AI research into the same conversation.
            </p>
            <a href="#research" className="link-arrow">The purpose behind our platform <ArrowRight size={14} /></a>
          </div>
          <div className="points">
            <div className="point"><ScanSearch size={18} /><div><b>Find clarity in complexity</b><span>Tax, licensing, employment, financing, and trade — connected to trusted information.</span></div></div>
            <div className="point"><ShieldCheck size={18} /><div><b>Trust evidence, not assumptions</b><span>Source references, transparent uncertainty, and NOT_ENOUGH_EVIDENCE instead of guessing.</span></div></div>
            <div className="point"><TrendingUp size={18} /><div><b>Make your next move with confidence</b><span>Understand your options before making a decision for your business.</span></div></div>
          </div>
        </div>
      </section>

      <section className="section center" id="research">
        <span className="eyebrow plain">The research behind the assistant</span>
        <h2 style={{ marginTop: 14 }}>Seven Configurations.<br />One Fair Comparison.</h2>
        <p className="sub">Base generator yang sama, satu variabel berubah per langkah, diuji pada split dev dan locked test.</p>
        <div className="configs">
          {configs.map(([id, name, desc]) => (
            <div className="cfg" key={id}>
              <span className="id">{id}</span>
              <h4>{name}</h4>
              <p>{desc}</p>
            </div>
          ))}
        </div>

        <div style={{ marginTop: 84 }}>
          <span className="eyebrow plain">Ablation &amp; written hypotheses</span>
          <h2 style={{ marginTop: 14, fontSize: 32 }}>Every Claim Earns Its Evidence.</h2>
          <p className="sub">Hipotesis ditulis sebelum eksperimen dijalankan, hasil dilaporkan apa adanya sebagai mean ± std dari ≥ 3 run.</p>
        </div>
        <div className="ablation-list">
          {ablations.map(([id, name, desc]) => (
            <div className="ablation-row" key={id}>
              <span className="id">{id}</span>
              <div><b>{name}</b><span>{desc}</span></div>
            </div>
          ))}
        </div>
      </section>

      <section className="cta">
        <Layers size={26} style={{ marginBottom: 14, opacity: .8 }} />
        <h2>Run the experiment. Read the evidence.</h2>
        <p>Jalankan B0–B6 dan ablation A1–A7 dari satu antarmuka: manifest run, hash split, trace, dan metrik tercatat otomatis.</p>
        <Link to="/app/experiments" className="btn btn-light btn-lg">Open the Lab <ArrowUpRight size={14} /></Link>
      </section>

      <footer className="footer">
        <Logo />
        <span>Hasil bukan keputusan resmi instansi. Sistem bekerja pada snapshot korpus bertanggal, bukan real-time.</span>
      </footer>
    </div>
  )
}
