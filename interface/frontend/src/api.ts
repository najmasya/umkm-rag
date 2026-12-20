export type Verdict = 'SUPPORTED' | 'REFUTED' | 'NOT_ENOUGH_EVIDENCE'

export interface Spec {
  retrieval: 'none' | 'dense' | 'keyword' | 'hybrid'
  k: number
  context_tokens: number
  prompt: string
  chunking: string
  rerank: boolean
  adaptive: boolean
  max_retries: number
  verifier: boolean
  adapter: boolean
  tools: boolean
  tool_budget: number
}

export interface ConfigDef {
  id: string
  name: string
  tier: string
  summary: string
  differs: string
  measures: string
  parent: string | null
  spec: Spec
  issues: string[]
}

export interface VariantDef {
  id: string
  label: string
  overrides: Record<string, unknown>
  spec: Spec
  issues: string[]
}

export interface Hypothesis {
  text: string
  saved_at: string | null
  is_default: boolean
  locked: boolean
}

export interface AblationDef {
  id: string
  name: string
  base: string
  variable: string
  measures: string
  variants: VariantDef[]
  hypothesis: Hypothesis
}

export interface Catalog {
  configs: ConfigDef[]
  ablations: AblationDef[]
}

export interface Evidence {
  doc_id: string
  passage_id: string
  label: string
  version?: string
  valid_time?: string
}

export interface AtomicClaim {
  id: string
  text: string
  verdict: Verdict
  evidence_for: Evidence[]
  evidence_against: Evidence[]
  rationale: string
}

export interface Contract {
  claim: string
  as_of: string
  atomic_claims: AtomicClaim[]
  final_verdict: Verdict
  abstain_reason: string | null
  clarification_needed: string | string[] | null
  verification_flags: string[]
}

export interface ContextItem {
  label: string
  chunk_id: string
  doc_id: string
  document_title?: string
  heading_path?: string
  domain?: string
  effective_date?: string
  status_hukum?: string
  score: number
  excerpt: string
  cited: boolean
}

export interface TraceStep {
  step: string
  at_ms: number
  duration_ms: number
  [key: string]: unknown
}

export interface VerifyResult {
  trace_id: string
  config_id: string
  mode: 'live' | 'demo'
  demo: boolean
  contract: Contract
  context: ContextItem[]
  tools: null | {
    calls: { tool: string; args: unknown; authorized: boolean; valid_args: boolean; ok: boolean; error?: string; duration_ms: number }[]
    total_calls: number
    tool_correctness: number | null
    unsafe_calls: number
    budget_exceeded: boolean
    budget: number
  }
  usage: Record<string, number>
  fallbacks: string[]
  trace: TraceStep[]
  versions: Record<string, unknown>
}

export interface MetricStat {
  mean: number | null
  std: number | null
  values: (number | null)[]
}

export interface RunManifest {
  run_id: string
  created_at: string
  label: string
  config_id: string
  ablation_id: string | null
  variant_id: string | null
  kind: string
  ref: string
  parent: string | null
  spec: Spec
  split: string
  n_instances: number
  repeats: number
  seeds: number[]
  stage: 'retrieval' | 'full'
  mode: 'live' | 'demo'
  demo: boolean
  valid_for_reporting: boolean
  split_locked: boolean
  split_hashes: Record<string, { n: number; sha256: string } | string>
  versions: Record<string, unknown>
  prompt_registry: Record<string, { version: string; sha256: string }>
  note: string
}

export interface RunState {
  status: 'queued' | 'running' | 'completed' | 'failed' | 'cancelled' | 'interrupted'
  done: number
  total: number
  error: string | null
}

export interface RunSummary {
  overall: Record<string, MetricStat>
  by_slice: Record<string, Record<string, MetricStat>>
  repeats: number
  errors: number
}

export interface Run {
  manifest: RunManifest
  state: RunState
  summary?: RunSummary
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`/api${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })
  if (!res.ok) {
    let detail = res.statusText
    try {
      const body = await res.json()
      detail = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail)
    } catch {
      /* ignore */
    }
    throw new Error(detail)
  }
  return res.json()
}

const post = <T,>(path: string, body: unknown) => request<T>(path, { method: 'POST', body: JSON.stringify(body) })

export const api = {
  health: (force = false) => request<any>(`/health?force=${force}`),
  config: () => request<any>('/config'),
  catalog: () => request<Catalog>('/catalog'),
  verify: (body: unknown) => post<VerifyResult>('/verify', body),
  chat: (body: unknown) => post<{ reply: string; result: VerifyResult }>('/chat', body),
  benchmark: (params: Record<string, string | number>) =>
    request<any>('/benchmark?' + new URLSearchParams(Object.entries(params).map(([k, v]) => [k, String(v)]))),
  lockSplit: () => post<any>('/split/lock', {}),
  sources: () => request<any>('/sources'),
  prompts: () => request<any[]>('/prompts'),
  runs: () => request<Run[]>('/runs'),
  run: (id: string) => request<Run>(`/runs/${id}`),
  runItems: (id: string, repeat = 0, offset = 0, limit = 100) =>
    request<{ total: number; items: any[] }>(`/runs/${id}/items?repeat=${repeat}&offset=${offset}&limit=${limit}`),
  startRun: (body: unknown) => post<RunManifest>('/runs', body),
  cancelRun: (id: string) => post<any>(`/runs/${id}/cancel`, {}),
  saveHypothesis: (id: string, text: string) =>
    request<Hypothesis>(`/ablations/${id}/hypothesis`, { method: 'PUT', body: JSON.stringify({ text }) }),
  traces: () => request<any[]>('/traces'),
  trace: (id: string) => request<VerifyResult>(`/traces/${id}`),
}

export const pct = (v: number | null | undefined, digits = 1) =>
  v === null || v === undefined ? '—' : `${(v * 100).toFixed(digits)}%`
export const num = (v: number | null | undefined, digits = 3) =>
  v === null || v === undefined ? '—' : v.toFixed(digits)
