"""API FastAPI untuk antarmuka eksperimen UMKM Intelligence (ProjectPlan v0.2 Bagian 15)."""
import json
import time
from datetime import date
from pathlib import Path
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import benchmark, catalog, runner, settings
from .pipelines import ENGINE, PROMPTS, Unavailable, versions
from src.retrieval import chunking, metadata

app = FastAPI(title='UMKM Lab API', version='0.2')
app.add_middleware(CORSMiddleware, allow_origins=['http://localhost:5173', 'http://127.0.0.1:5173'],
                   allow_methods=['*'], allow_headers=['*'])
TRACE_DIR = settings.LOGS_DIR / 'traces'
TRACE_DIR.mkdir(parents=True, exist_ok=True)
REQUEST_LOG = settings.LOGS_DIR / 'requests.jsonl'


class Profile(BaseModel):
    kategori: Optional[str] = None
    jenis_produk: Optional[str] = None
    skala: Optional[str] = None
    metode_produksi: Optional[str] = None
    nib: Optional[str] = None
    halal: Optional[str] = None
    izin_produk: Optional[str] = None
    label_text: Optional[str] = None


class Filters(BaseModel):
    domain: Optional[str] = None
    instansi: Optional[str] = None
    tahun: Optional[str] = None
    status_hukum: Optional[str] = None


class VerifyRequest(BaseModel):
    claim: str = Field(..., max_length=4000)
    as_of: Optional[str] = None
    config_id: str = 'B3'
    variant_id: Optional[str] = None
    parent: Optional[Literal['B4', 'B5']] = None
    overrides: dict = {}
    profile: Optional[Profile] = None
    filters: Optional[Filters] = None
    run_mode: Literal['auto', 'live', 'demo'] = 'auto'
    seed: int = 42


class ChatRequest(VerifyRequest):
    pass


class RunRequest(BaseModel):
    kind: Literal['config', 'variant']
    ref: str
    parent: Optional[Literal['B4', 'B5']] = None
    overrides: dict = {}
    split: Literal['train', 'dev', 'test'] = 'dev'
    limit: Optional[int] = Field(None, ge=1, le=100)
    repeats: int = Field(3, ge=1, le=5)
    stage: Literal['retrieval', 'full'] = 'retrieval'
    run_mode: Literal['auto', 'live', 'demo'] = 'auto'
    slices: Optional[list[str]] = None
    seed: int = 42
    note: str = ''


class HypothesisRequest(BaseModel):
    text: str = Field(..., min_length=10, max_length=2000)


def _spec_for(request):
    try:
        if request.variant_id:
            ablation, _, spec = catalog.resolve_variant(request.variant_id)
            config_id = ablation['base']
        else:
            config_id = request.config_id
            spec = catalog.build_spec(config_id)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc
    if request.parent == 'B5' and config_id == 'B6':
        spec['adapter'] = True
    spec.update(request.overrides or {})
    return config_id, spec


def _run_single(request):
    config_id, spec = _spec_for(request)
    try:
        result = ENGINE.run(spec, request.claim, as_of=request.as_of or date.today().isoformat(),
                            profile=request.profile.model_dump(exclude_none=True) if request.profile else None,
                            filters=request.filters.model_dump(exclude_none=True) if request.filters else None,
                            run_mode=request.run_mode, seed=request.seed, config_id=config_id)
    except Unavailable as exc:
        raise HTTPException(409, str(exc)) from exc
    except (ValueError, RuntimeError, OSError) as exc:
        raise HTTPException(500, f'Pipeline gagal: {exc}') from exc
    (TRACE_DIR / f"{result['trace_id']}.json").write_text(json.dumps(result, ensure_ascii=False), encoding='utf-8')
    with open(REQUEST_LOG, 'a', encoding='utf-8') as stream:
        stream.write(json.dumps({'trace_id': result['trace_id'], 'at': time.strftime('%Y-%m-%dT%H:%M:%S'),
                                 'config_id': config_id, 'variant_id': request.variant_id, 'mode': result['mode'],
                                 'claim': request.claim[:200], 'verdict': result['contract']['final_verdict'],
                                 'flags': result['contract']['verification_flags'], 'fallbacks': result['fallbacks'],
                                 'latency_ms': result['usage']['latency_ms'], 'tokens': result['usage']['total_tokens']},
                                ensure_ascii=False) + '\n')
    return result


def compose_reply(result):
    contract = result['contract']
    label = {'SUPPORTED': 'Klaim didukung oleh dokumen yang ditemukan.',
             'REFUTED': 'Klaim bertentangan dengan dokumen yang ditemukan.',
             'NOT_ENOUGH_EVIDENCE': 'Bukti pada korpus belum cukup untuk menyimpulkan.'}[contract['final_verdict']]
    lines = [label]
    for item in contract['atomic_claims']:
        cites = ', '.join(f"[{e['label']}]" for e in item['evidence_for'] + item['evidence_against'])
        lines.append(f"- {item['text']} → {item['verdict']} {cites}".strip())
        if item['rationale']:
            lines.append(f"  {item['rationale']}")
    if contract['abstain_reason']:
        lines.append(f"Alasan abstain: {contract['abstain_reason']}")
    if contract['clarification_needed']:
        lines.append(f"Perlu klarifikasi: {contract['clarification_needed']}")
    lines.append('Hasil ini bukan keputusan resmi instansi; verifikasi ke OSS/BPOM/BPJPH/DJP bila perlu.')
    return '\n'.join(lines)


@app.get('/api/health')
def health(force: bool = False):
    return ENGINE.health(force)


@app.get('/api/config')
def get_config():
    rows = benchmark.load_rows()
    documents = metadata.load_documents()
    return {'versions': versions(), 'health': ENGINE.health(), 'split': benchmark.lock_state(rows),
            'benchmark': benchmark.stats(rows), 'corpus_documents': len(documents),
            'corpus_requirement': 300, 'snapshot': settings.CORPUS_SNAPSHOT_DATE}


@app.get('/api/catalog')
def get_catalog():
    health_report = ENGINE.health()
    configs = []
    for item in catalog.CONFIGS:
        spec = catalog.build_spec(item['id'])
        issues = []
        if spec['adapter'] and not health_report['ollama'].get('lora_present'):
            issues.append('Adapter LoRA/QLoRA belum tersedia (set UMKM_LORA_MODEL).')
        if not chunking.is_ready(spec['chunking']):
            issues.append(f"Index chunking '{spec['chunking']}' belum dibangun.")
        configs.append({**item, 'spec': spec, 'issues': issues})
    ablations = []
    hypotheses = runner.load_hypotheses()
    for ablation in catalog.ABLATIONS:
        variants = []
        for variant in ablation['variants']:
            _, _, spec = catalog.resolve_variant(variant['id'])
            issues = []
            if spec['adapter'] and not health_report['ollama'].get('lora_present'):
                issues.append('Adapter LoRA/QLoRA belum tersedia.')
            if not chunking.is_ready(spec['chunking']):
                issues.append(f"Index chunking '{spec['chunking']}' belum dibangun.")
            variants.append({**variant, 'spec': spec, 'issues': issues})
        ablations.append({**{k: v for k, v in ablation.items() if k != 'variants'}, 'variants': variants,
                          'hypothesis': hypotheses[ablation['id']]})
    return {'configs': configs, 'ablations': ablations, 'default_spec': catalog.DEFAULT_SPEC}


@app.put('/api/ablations/{ablation_id}/hypothesis')
def put_hypothesis(ablation_id: str, body: HypothesisRequest):
    try:
        return runner.save_hypothesis(ablation_id, body.text)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc


@app.post('/api/verify')
def verify(request: VerifyRequest):
    return _run_single(request)


@app.post('/api/chat')
def chat(request: ChatRequest):
    result = _run_single(request)
    return {'reply': compose_reply(result), 'result': result}


@app.get('/api/benchmark')
def get_benchmark(split: Optional[str] = None, slice: Optional[str] = None, q: Optional[str] = None,
                  offset: int = 0, limit: int = Query(50, le=200)):
    rows = benchmark.load_rows()
    summary = benchmark.stats(rows)
    if split:
        rows = [r for r in rows if r['split'] == split]
    if slice:
        rows = [r for r in rows if r['slice'] == slice]
    if q:
        rows = [r for r in rows if q.lower() in r['question'].lower() or q.lower() in r['id'].lower()]
    return {'stats': summary, 'total': len(rows), 'items': [benchmark.public_row(r) for r in rows[offset:offset + limit]]}


@app.post('/api/split/lock')
def lock_split():
    try:
        return benchmark.lock_test()
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc


@app.get('/api/sources')
def sources():
    documents = list(metadata.load_documents().values())
    by_domain = {}
    items = []
    for doc in documents:
        domain = doc.get('domain') or 'lainnya'
        by_domain[domain] = by_domain.get(domain, 0) + 1
        items.append({key: doc.get(key) for key in ('document_id', 'document_title', 'document_type', 'publication_year',
                                                      'issuing_institution', 'status_hukum', 'effective_date', 'domain',
                                                      'topic', 'chunk_count', 'source_path')})
    return {'total': len(items), 'requirement': 300, 'by_domain': by_domain, 'items': items,
            'domain_labels': metadata.DOMAIN_LABELS}


@app.get('/api/prompts')
def prompts():
    return [{k: v for k, v in p.items()} for p in PROMPTS.values()]


@app.post('/api/runs')
def create_run(request: RunRequest):
    try:
        return runner.start(request.model_dump())
    except Unavailable as exc:
        raise HTTPException(409, str(exc)) from exc
    except (ValueError, KeyError) as exc:
        raise HTTPException(400, str(exc)) from exc


@app.get('/api/runs')
def list_runs():
    return runner.list_runs()


@app.get('/api/runs/{run_id}')
def get_run(run_id: str):
    try:
        return runner.get_run(run_id)
    except KeyError as exc:
        raise HTTPException(404, 'Run tidak ditemukan') from exc


@app.get('/api/runs/{run_id}/items')
def get_run_items(run_id: str, offset: int = 0, limit: int = Query(50, le=500), repeat: int = 0):
    return runner.get_items(run_id, offset, limit, repeat)


@app.post('/api/runs/{run_id}/cancel')
def cancel_run(run_id: str):
    try:
        runner.cancel(run_id)
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc
    return {'ok': True}


@app.get('/api/traces')
def list_traces(limit: int = Query(50, le=200)):
    if not REQUEST_LOG.is_file():
        return []
    lines = REQUEST_LOG.read_text(encoding='utf-8').splitlines()[-limit:]
    return [json.loads(line) for line in reversed(lines)]


@app.get('/api/traces/{trace_id}')
def get_trace(trace_id: str):
    path = TRACE_DIR / f'{Path(trace_id).name}.json'
    if not path.is_file():
        raise HTTPException(404, 'Trace tidak ditemukan')
    return json.loads(path.read_text(encoding='utf-8'))


# Sajikan build frontend (production) bila ada.
DIST = settings.INTERFACE_DIR / 'frontend' / 'dist'
if DIST.is_dir():
    app.mount('/assets', StaticFiles(directory=DIST / 'assets'), name='assets')

    @app.get('/{path:path}')
    def spa(path: str):
        target = DIST / path
        return FileResponse(target if path and target.is_file() else DIST / 'index.html')
