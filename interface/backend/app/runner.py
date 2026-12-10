"""Eksekusi eksperimen: run manifest, raw output per item, repeatability >= 3 run."""
import json
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from . import benchmark, catalog, metrics, settings
from .pipelines import ENGINE, PROMPTS, Unavailable, versions
from src.retrieval import chunking, metadata

_EXECUTOR = ThreadPoolExecutor(max_workers=1)
_STATE = {}          # run_id -> {'status', 'done', 'total', 'cancel', 'error'}
_LOCK = threading.Lock()


def doc_of(chunk_id):
    if not chunk_id:
        return chunk_id
    for sep in ('_FX', '_C'):
        if sep in chunk_id:
            return chunk_id.split(sep, 1)[0]
    return chunk_id


def _write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


def hypothesis_path():
    return settings.DATA_DIR / 'hypotheses.json'


def load_hypotheses():
    path = hypothesis_path()
    saved = json.loads(path.read_text(encoding='utf-8')) if path.is_file() else {}
    out = {}
    for ablation in catalog.ABLATIONS:
        entry = saved.get(ablation['id'])
        has_runs = any(r['manifest'].get('ablation_id') == ablation['id'] for r in list_runs(full=False))
        out[ablation['id']] = {'text': entry['text'] if entry else ablation['default_hypothesis'],
                               'saved_at': entry['saved_at'] if entry else None,
                               'is_default': entry is None, 'locked': has_runs}
    return out


def save_hypothesis(ablation_id, text):
    catalog.get_ablation(ablation_id)
    if load_hypotheses()[ablation_id]['locked']:
        raise ValueError('Hipotesis terkunci: sudah ada run untuk ablation ini. Hipotesis harus ditulis sebelum dijalankan.')
    path = hypothesis_path()
    saved = json.loads(path.read_text(encoding='utf-8')) if path.is_file() else {}
    saved[ablation_id] = {'text': text.strip(), 'saved_at': datetime.now(timezone.utc).isoformat()}
    _write(path, saved)
    return load_hypotheses()[ablation_id]


def _resolve(request):
    ref, overrides = request['ref'], dict(request.get('overrides') or {})
    if request['kind'] == 'variant':
        ablation, variant, spec = catalog.resolve_variant(ref)
        if request.get('parent') in ('B4', 'B5') and ablation['base'] == 'B6':
            spec['adapter'] = request['parent'] == 'B5'
        spec.update(overrides)
        return {'ablation_id': ablation['id'], 'variant_id': variant['id'], 'label': f"{ablation['id']} · {variant['label']}",
                'config_id': ablation['base']}, spec
    spec = catalog.build_spec(ref, overrides)
    if ref == 'B6' and request.get('parent') == 'B5':
        spec['adapter'] = True
    return {'ablation_id': None, 'variant_id': None, 'label': catalog.get_config(ref)['name'], 'config_id': ref}, spec


def start(request):
    meta, spec = _resolve(request)
    split = request.get('split', 'dev')
    if split == 'test':
        state = benchmark.lock_state()
        if not state['locked']:
            raise ValueError('Split test belum di-lock. Lock dulu (hash dicatat) sebelum evaluasi test.')
        if not state['intact']:
            raise ValueError('Split/benchmark berubah setelah lock. Evaluasi test dibatalkan.')
    mode = ENGINE.resolve_mode(request.get('run_mode', 'auto'))
    if spec['adapter'] and mode == 'live':
        health = ENGINE.health()
        if not settings.LORA_MODEL or not health['ollama'].get('lora_present'):
            raise Unavailable('Adapter LoRA/QLoRA belum tersedia (set UMKM_LORA_MODEL).')
    rows = benchmark.select(split, request.get('limit'), request.get('slices'))
    if not rows:
        raise ValueError('Tidak ada instance pada subset ini.')
    repeats = max(1, min(int(request.get('repeats', 3)), 5))
    run_id = time.strftime('%Y%m%d-%H%M%S-') + uuid.uuid4().hex[:4]
    seed = int(request.get('seed', 42))
    lock = benchmark.lock_state()
    manifest = {
        'run_id': run_id, 'created_at': datetime.now(timezone.utc).isoformat(), **meta, 'kind': request['kind'],
        'ref': request['ref'], 'parent': request.get('parent'), 'spec': spec, 'split': split, 'limit': request.get('limit'),
        'n_instances': len(rows), 'repeats': repeats, 'seeds': [seed + i for i in range(repeats)], 'stage': request.get('stage', 'retrieval'),
        'mode': mode, 'demo': mode == 'demo', 'valid_for_reporting': mode == 'live' and (split != 'test' or lock['locked']),
        'split_hashes': lock['current'], 'split_locked': lock['locked'], 'versions': versions(),
        'chunking_index': chunking.index_stats(spec['chunking']),
        'prompt_registry': {k: {'version': p['version'], 'sha256': p['sha256']} for k, p in PROMPTS.items()},
        'sampling': {'temperature': settings.TEMPERATURE, 'top_p': settings.TOP_P, 'seed_base': seed},
        'note': request.get('note', ''),
    }
    path = settings.RUNS_DIR / run_id
    path.mkdir(parents=True, exist_ok=True)
    _write(path / 'manifest.json', manifest)
    if split == 'test':
        benchmark.log_test_access(run_id, request['ref'])
    with _LOCK:
        _STATE[run_id] = {'status': 'queued', 'done': 0, 'total': len(rows) * repeats, 'cancel': False, 'error': None}
    _EXECUTOR.submit(_execute, run_id, manifest, spec, rows)
    return manifest


def _execute(run_id, manifest, spec, rows):
    state = _STATE[run_id]
    state['status'] = 'running'
    path = settings.RUNS_DIR / run_id
    repeat_summaries, first_items = [], []
    try:
        with open(path / 'items.jsonl', 'w', encoding='utf-8') as out:
            for repeat, seed in enumerate(manifest['seeds']):
                items = []
                for row in rows:
                    if state['cancel']:
                        raise InterruptedError('dibatalkan pengguna')
                    error = None
                    try:
                        result = ENGINE.run(spec, row['question'], as_of=manifest['versions']['corpus_snapshot'],
                                            run_mode=manifest['mode'], seed=seed, config_id=manifest['config_id'],
                                            retrieval_only=manifest['stage'] == 'retrieval')
                    except Exception as exc:  # noqa: BLE001 - satu item gagal tidak menghentikan run
                        error, result = str(exc), None
                    record = {'run_id': run_id, 'repeat': repeat, 'seed': seed, 'instance_id': row['id'], 'slice': row['slice'],
                              'topic': row['topic'], 'difficulty': row['difficulty'], 'is_answerable': row['is_answerable'],
                              'error': error}
                    if result:
                        base_fn = lambda cid: chunking.base_chunks_of(cid, spec['chunking'])
                        item = metrics.item_metrics(row, result, doc_of, base_chunks_of=base_fn)
                        item.update(metrics.retrieval_metrics(row, result['retrieved_chunk_ids'], doc_of, base_chunks_of=base_fn))
                        record.update({'metrics': item, 'retrieved_chunk_ids': result['retrieved_chunk_ids'][:10],
                                       'context_chunk_ids': result['context_chunk_ids'], 'fallbacks': result['fallbacks'],
                                       'verdict': result['contract']['final_verdict'],
                                       'flags': result['contract']['verification_flags'],
                                       'atomic_claims': result['contract']['atomic_claims'],
                                       'tools': result['tools']['total_calls'] if result.get('tools') else None,
                                       'usage': result['usage']})
                        items.append({**item, '_slice': row['slice']})
                    out.write(json.dumps(record, ensure_ascii=False) + '\n')
                    out.flush()
                    state['done'] += 1
                repeat_summaries.append(_summarize(items))
                if repeat == 0:
                    first_items = items
        summary = {'overall': metrics.aggregate_repeats([s['overall'] for s in repeat_summaries]),
                   'by_slice': _by_slice(repeat_summaries), 'repeats': len(repeat_summaries),
                   'errors': sum(1 for line in open(path / 'items.jsonl', encoding='utf-8') if '"error": null' not in line)}
        _write(path / 'summary.json', summary)
        state['status'] = 'completed'
    except InterruptedError as exc:
        state.update(status='cancelled', error=str(exc))
    except Exception as exc:  # noqa: BLE001
        state.update(status='failed', error=str(exc))
    _write(path / 'state.json', {k: v for k, v in state.items() if k != 'cancel'})


def _summarize(items):
    by_slice = {}
    for item in items:
        by_slice.setdefault(item['_slice'], []).append(item)
    return {'overall': metrics.aggregate_items(items),
            'by_slice': {name: metrics.aggregate_items(group) for name, group in by_slice.items()}}


def _by_slice(repeat_summaries):
    names = {name for s in repeat_summaries for name in s['by_slice']}
    return {name: metrics.aggregate_repeats([s['by_slice'][name] for s in repeat_summaries if name in s['by_slice']])
            for name in names}


def cancel(run_id):
    state = _STATE.get(run_id)
    if not state or state['status'] not in ('queued', 'running'):
        raise ValueError('Run tidak sedang berjalan.')
    state['cancel'] = True


def get_state(run_id):
    if run_id in _STATE:
        return {k: v for k, v in _STATE[run_id].items() if k != 'cancel'}
    path = settings.RUNS_DIR / run_id / 'state.json'
    if path.is_file():
        return json.loads(path.read_text(encoding='utf-8'))
    return {'status': 'interrupted', 'done': 0, 'total': 0, 'error': 'Server direstart saat run berjalan.'}


def get_run(run_id):
    path = settings.RUNS_DIR / run_id
    if not (path / 'manifest.json').is_file():
        raise KeyError(run_id)
    out = {'manifest': json.loads((path / 'manifest.json').read_text(encoding='utf-8')), 'state': get_state(run_id)}
    if (path / 'summary.json').is_file():
        out['summary'] = json.loads((path / 'summary.json').read_text(encoding='utf-8'))
    return out


def get_items(run_id, offset=0, limit=50, repeat=0):
    items = []
    path = settings.RUNS_DIR / run_id / 'items.jsonl'
    if path.is_file():
        for line in open(path, encoding='utf-8'):
            record = json.loads(line)
            if record['repeat'] == repeat:
                items.append(record)
    return {'total': len(items), 'items': items[offset:offset + limit]}


def list_runs(full=True):
    runs = []
    for path in sorted(settings.RUNS_DIR.iterdir(), reverse=True):
        if (path / 'manifest.json').is_file():
            item = get_run(path.name)
            if not full:
                item.pop('summary', None)
            runs.append(item)
    return runs
