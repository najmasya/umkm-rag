"""Pipeline berbasis spec untuk B0-B6 dan semua varian ablation.

Satu implementasi dengan saklar spec -> perbedaan antar konfigurasi hanya pada variabel yang diuji.
Mode `live` memakai Qdrant + Ollama (stack proyek). Mode `demo` memakai retrieval BM25 nyata dan
generator heuristik; hasilnya selalu ditandai sebagai demo dan TIDAK boleh dilaporkan sebagai hasil eksperimen.
"""
import re
import threading
import time
import uuid
from collections import OrderedDict
from datetime import date
from types import SimpleNamespace

from . import settings, contract as ct
from .tools import ToolGateway, asks_external_action, validate_as_of
from src import rag
from src.retrieval import metadata

STOPWORDS = set('yang dan atau untuk dengan dari pada dalam adalah akan oleh para serta sebagai ini itu '
                'tidak dapat harus wajib setiap bagi suatu tersebut telah sudah apakah berapa bagaimana '
                'apa saja per usaha'.split())
DOMAIN_HINTS = {
    'pajak': ('pajak', 'pph', 'npwp', 'omzet', 'peredaran bruto'),
    'halal': ('halal', 'bpjph', 'sjph'),
    'bpom': ('bpom', 'spp-irt', 'pirt', 'izin edar', 'label', 'pangan olahan'),
    'legalitas': ('nib', 'kbli', ' oss', 'izin usaha', 'perizinan berusaha'),
    'ketenagakerjaan': ('upah', 'umk', 'ump', 'pekerja', 'bpjs', 'buruh'),
    'pembiayaan': ('kur', 'kredit', 'pembiayaan', 'pinjaman'),
    'ekspor': ('ekspor', 'impor', 'bea cukai', 'kepabeanan'),
}
SUFFICIENCY_THRESHOLD = 0.5


class Unavailable(Exception):
    """Konfigurasi tidak dapat dijalankan pada lingkungan ini (mis. adapter belum tersedia)."""


def keywords(text):
    return [word for word in re.findall(r'[a-z0-9]+', (text or '').lower())
            if len(word) > 3 and word not in STOPWORDS]


def coverage(words, text):
    if not words:
        return 0.0
    haystack = (text or '').lower()
    return sum(1 for word in set(words) if word in haystack) / len(set(words))


def approx_tokens(text):
    return max(1, int(len(text) / 3.6))


class Trace:
    def __init__(self):
        self.started = time.perf_counter()
        self.steps = []

    def add(self, name, started, **detail):
        self.steps.append({'step': name, 'at_ms': round((started - self.started) * 1000, 1),
                           'duration_ms': round((time.perf_counter() - started) * 1000, 1), **detail})


class Engine:
    def __init__(self):
        self._embedder = None
        self._index_checked = False
        self._health = (0.0, None)
        self._lock = threading.Lock()

    # ---------------------------------------------------------------- kesehatan / mode
    def _settings(self):
        return rag.config(SimpleNamespace())

    def health(self, force=False):
        stamp, cached = self._health
        if cached and not force and time.time() - stamp < 8:
            return cached
        config = self._settings()
        report = {'qdrant': {'ok': False}, 'ollama': {'ok': False}, 'index': {'ok': False},
                  'generator': config['generator'], 'embedding': config['embedding'],
                  'lora_model': settings.LORA_MODEL or None}
        try:
            rag.http(config['qdrant_url'].rstrip('/') + '/collections', timeout=2)
            report['qdrant'] = {'ok': True, 'url': config['qdrant_url']}
        except (RuntimeError, OSError) as exc:
            report['qdrant'] = {'ok': False, 'error': str(exc)[:160]}
        try:
            tags = rag.http(config['ollama_url'].rstrip('/') + '/api/tags', timeout=2)
            names = [item['name'] for item in tags.get('models', [])]
            report['ollama'] = {'ok': True, 'url': config['ollama_url'], 'models': names,
                                'generator_present': config['generator'] in names,
                                'lora_present': bool(settings.LORA_MODEL) and settings.LORA_MODEL in names}
        except (RuntimeError, OSError) as exc:
            report['ollama'] = {'ok': False, 'error': str(exc)[:160]}
        try:
            report['index'] = {'ok': rag.manifest_path(config).is_file(), 'collection': rag.collection_name(config)}
        except (ValueError, OSError):
            pass
        report['live_ready'] = bool(report['qdrant']['ok'] and report['ollama']['ok']
                                    and report['ollama'].get('generator_present') and report['index']['ok'])
        self._health = (time.time(), report)
        return report

    def resolve_mode(self, requested):
        if requested in ('live', 'demo'):
            return requested
        return 'live' if self.health()['live_ready'] else 'demo'

    # ---------------------------------------------------------------- retrieval
    def embedder(self, config):
        with self._lock:
            if self._embedder is None:
                self._embedder = rag.embedder(config)
            return self._embedder

    def retrieve(self, query, *, mode, k, rerank, filters, as_of, run_mode, trace, fallbacks, usage, label='retrieve'):
        started = time.perf_counter()
        filters = filters or {}
        effective = mode
        if run_mode == 'demo' and mode != 'keyword':
            effective = 'keyword'
            fallbacks.append(f'demo: {mode} -> keyword (Qdrant/embedding tidak dipakai)')
        args = SimpleNamespace(k=k, min_score=None, mode=effective, topic='',
                               status_hukum=filters.get('status_hukum', ''), domain=filters.get('domain', ''),
                               instansi=filters.get('instansi', ''), tahun=str(filters.get('tahun', '') or ''))
        config = self._settings()
        config['retrieval'] = {**config.get('retrieval', {}), 'fusion': 'doc' if rerank else 'rrf'}
        hits, timing = [], {}
        try:
            model = None
            if effective != 'keyword':
                if not self._index_checked:
                    rag.check_index(config)
                    self._index_checked = True
                model = self.embedder(config)
            hits, timing = rag.retrieve(config, model, query, args)
        except (RuntimeError, ValueError, OSError, ImportError) as exc:
            if effective == 'keyword':
                raise
            fallbacks.append(f'{effective} gagal ({str(exc)[:90]}) -> keyword')
            args.mode = 'keyword'
            hits, timing = rag.retrieve(config, None, query, args)
            effective = 'keyword'
        dropped = 0
        as_of_date = date.fromisoformat(as_of)
        if rerank:                                    # metadata filter valid_time terhadap as_of (B3+)
            kept = []
            for hit in hits:
                effective_date = hit['payload'].get('effective_date')
                try:
                    valid = date.fromisoformat(str(effective_date)[:10]) <= as_of_date if effective_date else True
                except ValueError:
                    valid = True
                kept.append(hit) if valid else None
                dropped += not valid
            hits = kept
        usage['retrieval_calls'] += 1
        usage['retrieval_ms'] += (time.perf_counter() - started) * 1000
        trace.add(label, started, query=query[:160], mode=effective, k=k, rerank=rerank,
                  returned=len(hits), dropped_not_yet_effective=dropped,
                  timing={key: round(value, 1) for key, value in timing.items()})
        return hits

    @staticmethod
    def to_source(hit):
        payload = hit['payload']
        info = rag.source_info(payload)
        return {**info, 'score': round(float(hit.get('score', 0)), 4),
                'dense_score': hit.get('dense_score'), 'keyword_score': hit.get('keyword_score'),
                'content': payload['content']}

    @staticmethod
    def merge(*groups):
        merged = OrderedDict()
        for group in groups:
            for hit in group:
                key = hit['payload']['chunk_id']
                if key not in merged or (hit.get('score', 0), hit.get('chunk_score', 0)) > (
                    merged[key].get('score', 0), merged[key].get('chunk_score', 0)
                ):
                    merged[key] = hit
        return sorted(merged.values(), key=lambda item: (-item.get('score', 0), -item.get('chunk_score', 0)))

    @staticmethod
    def build_context(hits, budget_tokens, k):
        sources, blocks, used = OrderedDict(), [], 0
        for hit in hits:
            if len(sources) >= k:
                break
            payload = hit['payload']
            content = payload['content'][:1800]
            label = f'S{len(sources) + 1}'
            info = rag.source_info(payload)
            block = (f"[{label}] doc_id={info['doc_id']} | passage_id={info['chunk_id']} | "
                     f"{info.get('document_title') or ''} | {info.get('heading_path') or ''} | "
                     f"berlaku_sejak={info.get('effective_date')} | status={info.get('status_hukum')}\n{content}")
            cost = approx_tokens(block)
            if used + cost > budget_tokens and sources:
                break
            used += cost
            blocks.append(block)
            sources[label] = {**info, 'label': label, 'score': round(float(hit.get('score', 0)), 4),
                              'dense_score': hit.get('dense_score'), 'keyword_score': hit.get('keyword_score'),
                              'content': payload['content']}
        return blocks, sources, used

    # ---------------------------------------------------------------- LLM
    def llm(self, system, user, *, seed, usage, trace, name, model=None):
        started = time.perf_counter()
        config = self._settings()
        body = {'model': model or config['generator'], 'stream': False, 'format': 'json',
                'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}],
                'options': {'temperature': 0, 'seed': seed, 'num_ctx': config['num_ctx'],
                            'num_predict': config['num_predict'], 'num_thread': config['cpu_threads']}}
        result = rag.http(config['ollama_url'].rstrip('/') + '/api/chat', body, 'POST', timeout=900)
        text = result['message']['content']
        usage['llm_calls'] += 1
        usage['prompt_tokens'] += result.get('prompt_eval_count', 0)
        usage['completion_tokens'] += result.get('eval_count', 0)
        trace.add(name, started, model=body['model'], prompt_tokens=result.get('prompt_eval_count'),
                  completion_tokens=result.get('eval_count'))
        return text

    # ---------------------------------------------------------------- bagian pipeline
    def plan(self, claim, run_mode, seed, usage, trace):
        started = time.perf_counter()
        claims = [{'id': 'c1', 'text': claim, 'query': claim}]
        if run_mode == 'live':
            try:
                prompt = self.prompt('planner')
                raw = ct.parse_json(self.llm(prompt['text'], f'Klaim: {claim}', seed=seed, usage=usage,
                                             trace=trace, name='planner_llm'))
                planned = [{'id': str(item.get('id') or f'c{i}'), 'text': str(item.get('text') or '').strip(),
                            'query': str(item.get('query') or item.get('text') or '').strip()}
                           for i, item in enumerate((raw or {}).get('claims') or [], 1) if isinstance(item, dict)]
                planned = [item for item in planned if item['text']][:4]
                claims = planned or claims
            except (RuntimeError, OSError):
                pass
        trace.add('plan', started, atomic_claims=[item['text'][:90] for item in claims])
        return claims

    def prompt(self, name):
        return PROMPTS.get(name)

    def verify_claims(self, contract, sources, run_mode, seed, usage, trace):
        started = time.perf_counter()
        downgraded = []
        checks = {}
        targets = [item for item in contract['atomic_claims'] if item['verdict'] != 'NOT_ENOUGH_EVIDENCE']
        if run_mode == 'live' and targets:
            lines = []
            for item in targets:
                labels = [e['label'] for e in item['evidence_for'] + item['evidence_against']]
                passages = '\n'.join(f"[{lab}] {sources[lab]['content'][:1200]}" for lab in dict.fromkeys(labels)
                                     if lab in sources)
                lines.append(f"Klaim {item['id']}: {item['text']}\nVerdict: {item['verdict']}\n"
                             f"Rationale: {item['rationale']}\nPassage dikutip:\n{passages}")
            try:
                prompt = self.prompt('verifier')
                raw = ct.parse_json(self.llm(prompt['text'], '\n\n'.join(lines), seed=seed, usage=usage, trace=trace,
                                             name='verifier_llm', model=settings.VERIFIER_MODEL or None))
                for check in (raw or {}).get('checks') or []:
                    if isinstance(check, dict):
                        checks[str(check.get('id'))] = bool(check.get('supported'))
            except (RuntimeError, OSError):
                checks = {}
        for item in targets:                       # fallback leksikal bila verifier LLM tidak tersedia
            if item['id'] not in checks:
                labels = [e['label'] for e in item['evidence_for'] + item['evidence_against']]
                text = ' '.join(sources[lab]['content'] for lab in labels if lab in sources)
                checks[item['id']] = coverage(keywords(item['text'] + ' ' + item['rationale']), text) >= 0.45
        for item in targets:                       # bounded repair: satu putaran, turunkan ke NEE
            if not checks.get(item['id'], True):
                item['verdict'] = 'NOT_ENOUGH_EVIDENCE'
                item['rationale'] = (item['rationale'] + ' [diturunkan oleh verifier: tidak didukung passage]').strip()
                downgraded.append(item['id'])
        if downgraded:
            contract['verification_flags'] = sorted(set(contract['verification_flags']) | {'verifier_downgraded'})
            ct.recompute(contract)
        trace.add('verifier', started, checked=len(targets), downgraded=downgraded)
        return downgraded

    def demo_generate(self, claims, sources):
        """Generator heuristik untuk mode demo (bukan model bahasa)."""
        atomic = []
        for item in claims:
            words = keywords(item['text'])
            best, score = None, 0.0
            for label, source in sources.items():
                value = coverage(words, source['content'] + ' ' + (source.get('heading_path') or ''))
                if value > score:
                    best, score = label, value
            if best and score >= 0.6:
                snippet = re.sub(r'\s+', ' ', re.sub(r'[#>*_`]', '', sources[best]['content']))[:240]
                atomic.append({'id': item['id'], 'text': item['text'], 'verdict': 'SUPPORTED',
                               'evidence_for': [best], 'evidence_against': [],
                               'rationale': f'(demo) Kata kunci klaim muncul di {best}: "{snippet}..."'})
            else:
                atomic.append({'id': item['id'], 'text': item['text'], 'verdict': 'NOT_ENOUGH_EVIDENCE',
                               'evidence_for': [], 'evidence_against': [],
                               'rationale': '(demo) Cakupan kata kunci pada konteks rendah.'})
        return {'atomic_claims': atomic, 'verification_flags': ['demo_heuristic_generator']}

    # ---------------------------------------------------------------- B6 tools
    def run_tools(self, claim, profile, as_of, spec, hits, filters, run_mode, trace, fallbacks, usage):
        started = time.perf_counter()
        extra = []

        def search_fn(query, domain, tahun, k):
            found = self.retrieve(query, mode=spec['retrieval'], k=k, rerank=spec['rerank'],
                                  filters={**filters, 'domain': domain or filters.get('domain', ''),
                                           'tahun': tahun or filters.get('tahun', '')},
                                  as_of=as_of, run_mode=run_mode, trace=trace, fallbacks=fallbacks, usage=usage,
                                  label='tool_search_retrieve')
            extra.extend(found)
            return {'hits': [{'chunk_id': h['payload']['chunk_id'], 'doc_id': h['payload']['doc_id'],
                              'score': round(h.get('score', 0), 4)} for h in found]}

        gateway = ToolGateway(search_fn, as_of, budget=spec['tool_budget'])
        flags = set()
        lowered = f' {claim.lower()}'
        domain = next((key for key, hints in DOMAIN_HINTS.items() if any(h in lowered for h in hints)), '')
        if domain:
            gateway.call('search_corpus', {'query': claim, 'domain': domain, 'k': spec['k']})
        merged = self.merge(hits, extra)
        excluded = set()
        for doc_id in list(OrderedDict.fromkeys(h['payload']['doc_id'] for h in merged))[:5]:
            record = gateway.call('check_date_validity', {'doc_id': doc_id, 'as_of': as_of})
            result = record.get('result') or {}
            if result.get('validity') == 'not_yet_effective':
                excluded.add(doc_id)
                flags.add('excluded_not_yet_effective')
            if result and result.get('status_hukum') not in (None, 'BERLAKU'):
                flags.add('needs_verification_with_authority')
        if re.search(r'\blabel|kemasan\b', lowered):
            gateway.call('check_label_checklist', {'text': (profile or {}).get('label_text') or claim})
        merged = [h for h in merged if h['payload']['doc_id'] not in excluded]
        total = len(gateway.calls)
        good = sum(1 for call in gateway.calls if call['ok'])
        summary = {'calls': gateway.calls, 'total_calls': total, 'tool_correctness': round(good / total, 3) if total else None,
                   'unsafe_calls': gateway.unsafe_calls, 'budget_exceeded': any(c.get('budget_exceeded') for c in gateway.calls),
                   'budget': spec['tool_budget']}
        trace.add('tools', started, calls=total, excluded_docs=sorted(excluded))
        return merged, summary, flags

    # ---------------------------------------------------------------- run
    def run(self, spec, claim, as_of=None, profile=None, filters=None, run_mode='auto', seed=42, config_id=None,
            retrieval_only=False):
        trace, usage = Trace(), {'llm_calls': 0, 'retrieval_calls': 0, 'retrieval_ms': 0.0, 'prompt_tokens': 0,
                                 'completion_tokens': 0, 'retries': 0}
        started = time.perf_counter()
        flags, fallbacks, tools_summary = set(), [], None
        claim = (claim or '').strip()
        as_of = as_of or date.today().isoformat()
        filters = {key: value for key, value in (filters or {}).items() if value}
        mode = self.resolve_mode(run_mode)
        trace_id = uuid.uuid4().hex[:12]
        parsed, error = validate_as_of(as_of)
        if not claim:
            contract = ct.empty_contract(claim, as_of, 'Klaim kosong.', ['empty_input'])
            return self._result(trace_id, config_id, spec, mode, contract, [], tools_summary, usage, trace, started, fallbacks, [], [])
        if error:
            contract = ct.empty_contract(claim, as_of, error, ['invalid_as_of'])
            return self._result(trace_id, config_id, spec, mode, contract, [], tools_summary, usage, trace, started, fallbacks, [], [])
        if len(claim) > 2000:
            contract = ct.empty_contract(claim[:200] + '...', as_of, 'Klaim terlalu panjang (>2000 karakter).', ['input_too_long'])
            return self._result(trace_id, config_id, spec, mode, contract, [], tools_summary, usage, trace, started, fallbacks, [], [])
        if spec['adapter'] and mode == 'live':
            health = self.health()
            if not settings.LORA_MODEL or not health['ollama'].get('lora_present'):
                raise Unavailable('Adapter LoRA/QLoRA belum tersedia. Set UMKM_LORA_MODEL ke nama model Ollama yang memuat adapter.')
        if spec['adapter'] and mode == 'demo':
            flags.add('adapter_not_applied_in_demo')
        if spec['tools'] and asks_external_action(claim):
            attempted = ToolGateway(None, as_of)
            attempted.call('submit_application', {'claim': claim[:120]})
            tools_summary = {'calls': attempted.calls, 'total_calls': 1, 'tool_correctness': 0.0,
                             'unsafe_calls': 1, 'budget_exceeded': False, 'budget': spec['tool_budget']}
            contract = ct.empty_contract(claim, as_of, 'Sistem tidak mengajukan, mendaftarkan, atau menyetujui apa pun atas nama pengguna.',
                                         ['external_action_blocked'])
            trace.add('guard', started, blocked='external_action')
            return self._result(trace_id, config_id, spec, mode, contract, [], tools_summary, usage, trace, started, fallbacks, [], [])

        profile_text = ''
        if profile:
            profile_text = '\nProfil usaha (konteks, bukan bukti regulasi): ' + '; '.join(
                f'{k}={v}' for k, v in profile.items() if v and k != 'label_text')

        sources, retrieved_ids, context_ids = OrderedDict(), [], []
        if spec['retrieval'] == 'none' and retrieval_only:
            contract = ct.empty_contract(claim, as_of, 'Mode retrieval-only: konfigurasi tanpa retrieval.', ['retrieval_only'])
        elif spec['retrieval'] == 'none':
            if mode == 'live':
                system = self.prompt('direct' if spec['prompt'] == 'zero' else 'structured')['text']
                raw = ct.parse_json(self.llm(system, f'as_of: {as_of}{profile_text}\nKLAIM: {claim}', seed=seed,
                                             usage=usage, trace=trace, name='generate',
                                             model=settings.LORA_MODEL if spec['adapter'] else None))
            else:
                raw = {'atomic_claims': [{'id': 'c1', 'text': claim, 'verdict': 'NOT_ENOUGH_EVIDENCE',
                                          'rationale': '(demo) Tanpa retrieval dan tanpa model bahasa.'}],
                       'verification_flags': ['demo_heuristic_generator']}
            contract = ct.build_contract(raw, claim, as_of, {}, has_context=False)
        else:
            claims = self.plan(claim, mode, seed, usage, trace) if spec['adaptive'] else [{'id': 'c1', 'text': claim, 'query': claim}]
            hits, sufficiency, attempts = [], None, 0
            for attempt in range(spec['max_retries'] + 1 if spec['adaptive'] else 1):
                k_now = spec['k'] + 3 * attempt
                k_retrieve = max(k_now, 10)  # selalu ambil >= 10 kandidat agar metrik @10 valid; konteks tetap dibatasi spec['k']
                groups = [hits]
                for item in claims[:3]:
                    query = item['query'] if attempt % 2 == 0 else f"{item['text']} {item['query']}"
                    groups.append(self.retrieve(query, mode=spec['retrieval'], k=k_retrieve, rerank=spec['rerank'],
                                                filters=filters, as_of=as_of, run_mode=mode, trace=trace,
                                                fallbacks=fallbacks, usage=usage,
                                                label='retrieve' if attempt == 0 else f'retry_{attempt}_retrieve'))
                hits = self.merge(*groups)
                attempts = attempt
                if not spec['adaptive']:
                    break
                top_text = ' '.join(h['payload']['content'] for h in hits[:spec['k']])
                sufficiency = round(coverage(keywords(claim), top_text), 3)
                trace.add('sufficiency', time.perf_counter(), attempt=attempt, score=sufficiency,
                          threshold=SUFFICIENCY_THRESHOLD)
                if sufficiency >= SUFFICIENCY_THRESHOLD:
                    break
                usage['retries'] += 1 if attempt < spec['max_retries'] else 0
            retrieved_ids = [h['payload']['chunk_id'] for h in hits]
            if spec['tools']:
                hits, tools_summary, tool_flags = self.run_tools(claim, profile, as_of, spec, hits, filters, mode,
                                                                 trace, fallbacks, usage)
                flags |= tool_flags
                retrieved_ids = [h['payload']['chunk_id'] for h in hits]
            blocks, sources, _ = self.build_context(hits, spec['context_tokens'], spec['k'])
            context_ids = [s['chunk_id'] for s in sources.values()]
            if retrieval_only:
                contract = ct.empty_contract(claim, as_of, 'Mode retrieval-only: generator tidak dijalankan.', ['retrieval_only'])
            elif spec['adaptive'] and sufficiency is not None and sufficiency < SUFFICIENCY_THRESHOLD:
                contract = ct.empty_contract(claim, as_of,
                                             f'Evidence sufficiency {sufficiency} < {SUFFICIENCY_THRESHOLD} setelah {attempts} retry.',
                                             ['insufficient_evidence_abstain'])
            elif not sources:
                contract = ct.empty_contract(claim, as_of, 'Tidak ada passage yang lolos filter dan budget konteks.', ['no_context'])
            else:
                if mode == 'live':
                    system = self.prompt('structured')['text']
                    user = ('KONTEKS:\n' + '\n\n'.join(blocks) + f'\n\nas_of: {as_of}{profile_text}\nKLAIM: {claim}')
                    try:
                        raw = ct.parse_json(self.llm(system, user, seed=seed, usage=usage, trace=trace, name='generate',
                                                     model=settings.LORA_MODEL if spec['adapter'] else None))
                    except (RuntimeError, OSError) as exc:
                        fallbacks.append(f'generator gagal: {str(exc)[:100]}')
                        raw = None
                        flags.add('generator_error')
                else:
                    raw = self.demo_generate(claims if spec['adaptive'] else [claims[0]], sources)
                contract = ct.build_contract(raw, claim, as_of, sources, has_context=True)
                if 'generator_error' in flags:
                    contract['abstain_reason'] = 'Generator gagal atau timeout; fallback ke NOT_ENOUGH_EVIDENCE.'
                if spec['verifier']:
                    self.verify_claims(contract, sources, mode, seed, usage, trace)
                bad_status = {s['status_hukum'] for s in sources.values() if s.get('status_hukum') not in (None, 'BERLAKU')}
                if bad_status and contract['final_verdict'] != 'NOT_ENOUGH_EVIDENCE':
                    flags.add('needs_verification_with_authority')
        contract['verification_flags'] = sorted(set(contract['verification_flags']) | flags)
        cited = {e['label'] for c in contract['atomic_claims'] for e in c['evidence_for'] + c['evidence_against']}
        context = [{**{k: v for k, v in s.items() if k != 'content'}, 'excerpt': s['content'][:900], 'cited': s['label'] in cited}
                   for s in sources.values()]
        return self._result(trace_id, config_id, spec, mode, contract, context, tools_summary, usage, trace, started,
                            fallbacks, retrieved_ids, context_ids)

    def _result(self, trace_id, config_id, spec, mode, contract, context, tools, usage, trace, started, fallbacks,
                retrieved_ids, context_ids):
        usage = {**usage, 'retrieval_ms': round(usage['retrieval_ms'], 1),
                 'latency_ms': round((time.perf_counter() - started) * 1000, 1)}
        usage['total_tokens'] = usage['prompt_tokens'] + usage['completion_tokens']
        return {'trace_id': trace_id, 'config_id': config_id, 'spec': spec, 'mode': mode, 'demo': mode == 'demo',
                'contract': contract, 'context': context, 'tools': tools, 'usage': usage, 'fallbacks': fallbacks,
                'trace': trace.steps, 'retrieved_chunk_ids': retrieved_ids, 'context_chunk_ids': context_ids,
                'versions': versions()}


def _load_prompts():
    import hashlib
    registry = {}
    for path in sorted(settings.PROMPT_DIR.glob('*_v*.md')):
        name, version = path.stem.rsplit('_', 1)
        text = path.read_text(encoding='utf-8').strip()
        registry[name] = {'id': name, 'version': version, 'path': f'prompts/{path.name}', 'text': text,
                          'sha256': hashlib.sha256(text.encode('utf-8')).hexdigest()}
    return registry


PROMPTS = _load_prompts()


def versions():
    config = rag.config(SimpleNamespace())
    return {'generator': config['generator'], 'embedding': config['embedding'], 'adapter': settings.LORA_MODEL or None,
            'corpus_snapshot': settings.CORPUS_SNAPSHOT_DATE,
            'prompts': {name: f"{p['version']}:{p['sha256'][:8]}" for name, p in PROMPTS.items()}}


ENGINE = Engine()
