import { ReactNode } from 'react'
import { Verdict, Spec } from '../api'
import { Briefcase } from 'lucide-react'

export function Logo({ dark = false }: { dark?: boolean }) {
  return (
    <span className="logo">
      <span className="logo-mark">
        <Briefcase size={14} />
      </span>
      <span>
        UMKM <small>Lab</small>
      </span>
    </span>
  )
}

export function VerdictBadge({ verdict }: { verdict: Verdict }) {
  return <span className={`verdict ${verdict}`}>{verdict.replace(/_/g, ' ')}</span>
}

export function Chip({ children, tone = '', mono = false }: { children: ReactNode; tone?: string; mono?: boolean }) {
  return <span className={`chip ${tone} ${mono ? 'mono' : ''}`}>{children}</span>
}

export function Banner({ tone = 'info', children }: { tone?: 'info' | 'warn' | 'bad' | 'ok'; children: ReactNode }) {
  return <div className={`banner ${tone}`}>{children}</div>
}

export function SpecFlags({ spec }: { spec: Spec }) {
  return (
    <div className="spec-flags">
      <Chip tone="blue">{spec.retrieval === 'none' ? 'no retrieval' : spec.retrieval}</Chip>
      {spec.retrieval !== 'none' && <Chip>k={spec.k}</Chip>}
      {spec.retrieval !== 'none' && <Chip>{spec.context_tokens / 1000}k ctx</Chip>}
      <Chip>{spec.prompt}</Chip>
      {spec.rerank && <Chip tone="green">rerank + valid_time</Chip>}
      {spec.adaptive && <Chip tone="green">adaptive ×{spec.max_retries}</Chip>}
      {spec.verifier && <Chip tone="green">verifier</Chip>}
      {spec.adapter && <Chip tone="warn">LoRA adapter</Chip>}
      {spec.tools && <Chip tone="warn">tools ≤{spec.tool_budget}</Chip>}
      {spec.chunking !== 'fixed' && <Chip>{spec.chunking}</Chip>}
    </div>
  )
}

export function PageHead({ title, desc, children }: { title: string; desc?: string; children?: ReactNode }) {
  return (
    <div className="page-head">
      <div>
        <h1>{title}</h1>
        {desc && <p>{desc}</p>}
      </div>
      <div className="row">{children}</div>
    </div>
  )
}
