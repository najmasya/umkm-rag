import { useState } from 'react'
import { Banner } from './ui'

export interface RunOpts {
  split: 'train' | 'dev' | 'test'
  limit: number
  repeats: number
  stage: 'retrieval' | 'full'
  run_mode: 'live' | 'demo'
  seed: number
  note: string
}

export const defaultOpts: RunOpts = { split: 'dev', limit: 15, repeats: 3, stage: 'retrieval', run_mode: 'live', seed: 42, note: '' }

export function useRunOpts() {
  return useState<RunOpts>(defaultOpts)
}

export function RunOptions({ value, onChange }: { value: RunOpts; onChange: (v: RunOpts) => void }) {
  const set = <K extends keyof RunOpts>(k: K, v: RunOpts[K]) => onChange({ ...value, [k]: v })
  const onSplitChange = (next: RunOpts['split']) => {
    const defaultSize = next === 'test' ? 70 : 15
    const nextLimit = [15, 20, 30, 70].includes(value.limit) ? defaultSize : value.limit
    onChange({ ...value, split: next, limit: nextLimit })
  }
  return (
    <div className="stack">
      <div className="grid-3">
        <label className="field">Split
          <select value={value.split} onChange={(e) => onSplitChange(e.target.value as RunOpts['split'])}>
            <option value="dev">dev (15 — boleh tuning)</option>
            <option value="train">train (15 — cek fit/prompt)</option>
            <option value="test">test (70 — locked)</option>
          </select>
        </label>
        <label className="field">Jumlah instance
          <input type="number" min={1} max={100} value={value.limit} onChange={(e) => set('limit', Math.max(1, Number(e.target.value)))} />
        </label>
        <label className="field">Repeat (≥3 untuk klaim)
          <input type="number" min={1} max={5} value={value.repeats} onChange={(e) => set('repeats', Math.min(5, Math.max(1, Number(e.target.value))))} />
        </label>
      </div>
      <div className="grid-3">
        <label className="field">Tahap
          <select value={value.stage} onChange={(e) => set('stage', e.target.value as any)}>
            <option value="retrieval">retrieval-only (tanpa LLM, cepat)</option>
            <option value="full">full (generator + verdict)</option>
          </select>
        </label>
        <label className="field">Mode
          <select value={value.run_mode} onChange={(e) => set('run_mode', e.target.value as any)}>
            <option value="live">live</option><option value="demo">demo</option>
          </select>
        </label>
        <div className="field" style={{ justifyContent: 'flex-end' }}>
          <span className="small muted">Seed dasar dikunci: <b className="mono">42</b></span>
        </div>
      </div>
      <label className="field">Catatan eksperimen (opsional)<input value={value.note} onChange={(e) => set('note', e.target.value)} placeholder="mis. perubahan satu variabel: k 5 → 8" /></label>
      {value.split === 'test' && <Banner tone="warn">Split test dibuka dan dicatat pada access log. Gunakan hanya untuk evaluasi akhir; tidak boleh untuk tuning.</Banner>}
      {value.repeats < 3 && <Banner tone="info">Repeat &lt; 3: hasil hanya eksploratif; klaim “lebih baik” memerlukan ≥ 3 run independen.</Banner>}
      {value.run_mode === 'demo' && <Banner tone="info">Mode demo: hasil ditandai tidak valid untuk pelaporan.</Banner>}
    </div>
  )
}
