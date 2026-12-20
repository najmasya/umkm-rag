"""RAG UMKM dari korpus chunk hasil ekstraksi."""
import argparse
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
import uuid
from functools import lru_cache
from pathlib import Path

from src import citations, prompting, verdict
from src.retrieval import chunking, dense, filters, hybrid, keyword, metadata, rerank
from src.retrieval.types import RETRIEVAL_MODES


ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / 'extracted/jsonl/corpus_chunks.jsonl'
OUTPUT = ROOT / 'outputs'
EMBEDDINGS = ('intfloat/multilingual-e5-small', 'intfloat/multilingual-e5-base')
FILTERS = ('topic', 'status_hukum')
NO_CONTEXT = 'Informasi tidak ditemukan dalam dokumen yang dirujuk.'


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def corpus_hash():
    digest = hashlib.sha256()
    with CORPUS.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def load_chunks():
    chunks = {}
    with CORPUS.open(encoding='utf-8-sig') as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                chunk = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f'{CORPUS.name}:{number}: JSON tidak valid') from exc
            for key in ('chunk_id', 'doc_id', 'content'):
                if not isinstance(chunk, dict) or not isinstance(chunk.get(key), str) or not chunk[key].strip():
                    raise ValueError(f'{CORPUS.name}:{number}: {key} harus berupa teks tidak kosong')
            chunk_id = chunk['chunk_id']
            if chunk_id in chunks:
                raise ValueError(f'{CORPUS.name}:{number}: chunk_id duplikat: {chunk_id}')
            chunks[chunk_id] = chunk
    if not chunks:
        raise ValueError('Korpus tidak berisi chunk.')
    return chunks


def http(url, body=None, method=None, timeout=120):
    request = urllib.request.Request(
        url, data=None if body is None else json.dumps(body).encode('utf-8'),
        headers={'Content-Type': 'application/json', 'User-Agent': 'UMKM-RAG/1.0'}, method=method,
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode('utf-8', errors='replace')[:500]
        raise RuntimeError(f'{exc.code} {url}: {detail}') from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f'Tidak bisa menghubungi {url}: {exc.reason}') from exc


def config(args):
    settings = load(ROOT / 'src/config.json')
    if getattr(args, 'embedding', None):
        settings['embedding'] = args.embedding
    if settings['embedding'] not in EMBEDDINGS:
        raise ValueError(f"Model embedding tidak didukung: {settings['embedding']}")
    return settings


def collection_name(settings):
    return 'umkm_chunks_' + settings['embedding'].rsplit('/', 1)[-1]


def collection_url(settings):
    return settings['qdrant_url'].rstrip('/') + '/collections/' + collection_name(settings)


def manifest_path(settings):
    return OUTPUT / f'{collection_name(settings)}_manifest.json'


def embedder(settings):
    import torch
    from sentence_transformers import SentenceTransformer

    torch.set_num_threads(settings['cpu_threads'])
    return SentenceTransformer(settings['embedding'], device='cpu')

@lru_cache(maxsize=1)
def bm25_index():
    return keyword.BM25Index.from_chunks(load_chunks().values())


def embedding_inputs(model, content):
    prefix = 'passage: '
    tokenizer = model.tokenizer

    def token_count(text):
        return len(tokenizer.encode(text, truncation=False, verbose=False))

    limit = model.max_seq_length
    if token_count(prefix + content) <= limit:
        return [prefix + content]

    # Windows are only for embedding; Qdrant still stores one point per original chunk.
    offsets = tokenizer(content, add_special_tokens=False, return_offsets_mapping=True,
                        truncation=False, verbose=False)['offset_mapping']
    inputs = []
    start = 0
    while start < len(offsets):
        end = min(start + limit - token_count(prefix), len(offsets))
        while end > start:
            text = prefix + content[offsets[start][0]:offsets[end - 1][1]]
            if token_count(text) <= limit:
                break
            end -= 1
        if end == start:
            raise ValueError('Input tidak bisa dimuat dalam batas token model embedding.')
        inputs.append(text)
        start = end
    return inputs


def build(args):
    settings = config(args)
    url = collection_url(settings)
    name = collection_name(settings)
    collections = http(settings['qdrant_url'].rstrip('/') + '/collections')['result']['collections']
    exists = any(item['name'] == name for item in collections)
    if exists and not args.rebuild:
        raise ValueError(f'{name} sudah ada. Gunakan build --rebuild untuk mengganti koleksi ini.')

    digest = corpus_hash()
    chunks = list(load_chunks().values())
    model = embedder(settings)
    dimension = model.get_sentence_embedding_dimension()
    batch_size = settings['embedding_batch_size']
    if not isinstance(batch_size, int) or batch_size < 1:
        raise ValueError('embedding_batch_size harus berupa bilangan bulat positif.')

    started = time.perf_counter()
    if exists:
        http(url, method='DELETE')
    manifest_path(settings).unlink(missing_ok=True)
    http(url, {'vectors': {'size': dimension, 'distance': 'Cosine'}}, 'PUT')
    for field in FILTERS:
        http(url + '/index?wait=true', {'field_name': field, 'field_schema': 'keyword'}, 'PUT')

    long_chunks = 0
    for start in range(0, len(chunks), batch_size):
        batch = chunks[start:start + batch_size]
        windows = [embedding_inputs(model, chunk['content']) for chunk in batch]
        vectors = model.encode([text for group in windows for text in group], batch_size=batch_size,
                               normalize_embeddings=True, show_progress_bar=False)
        points = []
        cursor = 0
        for chunk, group in zip(batch, windows):
            count = len(group)
            long_chunks += count > 1
            point_id = uuid.uuid5(uuid.NAMESPACE_URL, f"{name}:{chunk['chunk_id']}")
            points.append({'id': str(point_id), 'payload': chunk,
                           'vector': vectors[cursor:cursor + count].mean(axis=0).tolist()})
            cursor += count
        http(url + '/points?wait=true', {'points': points}, 'PUT')
        indexed = start + len(batch)
        if indexed == len(chunks) or (start // batch_size) % 25 == 0:
            print(f'Koleksi {name}: {indexed}/{len(chunks)} chunk', flush=True)

    if corpus_hash() != digest:
        raise ValueError('Korpus berubah saat indexing. Jalankan build --rebuild.')
    manifest = {'collection': name, 'embedding': settings['embedding'], 'chunks': len(chunks),
                'embedding_dimension': dimension, 'long_chunks': long_chunks, 'corpus_sha256': digest,
                'index_seconds': round(time.perf_counter() - started, 2)}
    save(manifest_path(settings), manifest)
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


def check_index(settings):
    path = manifest_path(settings)
    if not path.is_file():
        raise ValueError('Manifest indeks tidak ditemukan. Jalankan build (gunakan --rebuild jika koleksi sudah ada).')
    if load(path)['corpus_sha256'] != corpus_hash():
        raise ValueError('Korpus berubah sejak indexing. Jalankan build --rebuild.')


def get_filter(args, documents=None):
    query_filter, _ = filters.build_filter(args, documents)
    return query_filter


def retrieval_settings(settings, args):
    options = settings.get('retrieval', {})
    mode = getattr(args, 'mode', None) or options.get('mode', 'hybrid')
    if mode not in RETRIEVAL_MODES:
        raise ValueError(f'Mode retrieval tidak dikenal: {mode}')
    return mode, options


def retrieve(settings, model, question, args):
    started = time.perf_counter()
    mode, options = retrieval_settings(settings, args)
    query_filter, allowed_doc_ids = filters.build_filter(args)
    timing = {'query_embedding_ms': 0.0, 'dense_ms': 0.0, 'keyword_ms': 0.0, 'fusion_ms': 0.0}
    if allowed_doc_ids is not None and not allowed_doc_ids:
        timing['retrieval_ms'] = (time.perf_counter() - started) * 1000
        return [], timing

    k = args.k
    min_score = getattr(args, 'min_score', None)
    chunk_strategy = getattr(args, 'chunking', None) or 'heading_aware'
    if chunk_strategy not in chunking.STRATEGIES:
        raise ValueError(f'Strategi chunking tidak dikenal: {chunk_strategy}')
    url = collection_url(settings)
    chunk_filter = lambda chunk: filters.chunk_matches(args, chunk)
    max_per_doc = max(1, int(options.get('max_chunks_per_doc', 1) or 1))
    multiplier = int(options.get('candidate_multiplier', 10))
    minimum = int(options.get('candidate_min', 100))
    candidates = max(k * multiplier, minimum)
    bm25 = bm25_index() if chunk_strategy == 'heading_aware' else chunking.bm25_for(chunk_strategy)

    def _dense_search():
        if chunk_strategy == 'heading_aware':
            return dense.search(model, question, candidates, http, url, query_filter, min_score)
        return chunking.dense_search_strategy(
            chunk_strategy, settings, model, question, candidates, http,
            query_filter, allowed_doc_ids, chunk_filter, min_score,
        )

    if mode == 'dense':
        hits, timing = _dense_search()
        hits = rerank.diversify(hits, k, max_per_doc)
    elif mode == 'keyword':
        hits, timing = bm25.search(question, candidates, allowed_doc_ids, chunk_filter)
        hits = rerank.diversify(hits, k, max_per_doc)
    else:
        dense_hits, dense_timing = _dense_search()
        keyword_hits, keyword_timing = bm25.search(
            question, candidates, allowed_doc_ids, chunk_filter,
        )
        fusion = str(options.get('fusion', 'doc')).casefold()
        if fusion == 'rrf':
            hits, fusion_timing = hybrid.reciprocal_rank_fusion(
                dense_hits, keyword_hits, k,
                rrf_k=float(options.get('rrf_k', 60)),
                dense_weight=float(options.get('dense_weight', 1.0)),
                keyword_weight=float(options.get('keyword_weight', 1.0)),
            )
        elif fusion == 'doc':
            hits, fusion_timing = rerank.fuse_documents(
                dense_hits, keyword_hits, k,
                dense_weight=float(options.get('dense_weight', 1.0)),
                keyword_weight=float(options.get('keyword_weight', 1.0)),
                aggregation=str(options.get('doc_aggregation', 'sum2')).casefold(),
                documents=metadata.load_documents(),
                primary_boost=float(options.get('primary_doc_boost', 1.0)),
                max_per_doc=max_per_doc,
            )
        elif fusion == 'rerank':
            hits, fusion_timing = rerank.rerank_passages(
                question, dense_hits, keyword_hits, k,
                dense_weight=float(options.get('dense_weight', 1.0)),
                keyword_weight=float(options.get('keyword_weight', 1.0)),
                aggregation=str(options.get('doc_aggregation', 'sum2')).casefold(),
                documents=metadata.load_documents(),
                primary_boost=float(options.get('primary_doc_boost', 1.0)),
                max_per_doc=max_per_doc,
            )
        else:
            raise ValueError(f'Metode fusi tidak dikenal: {fusion}')
        timing = {**dense_timing, **keyword_timing, **fusion_timing}

    documents = metadata.load_documents()
    hits = [{**hit, 'payload': metadata.enrich_payload(hit['payload'], documents)} for hit in hits]
    timing['retrieval_ms'] = (time.perf_counter() - started) * 1000
    return hits, timing


def source_info(payload):
    payload = metadata.enrich_payload(payload)
    return {key: payload.get(key) for key in (
        'chunk_id', 'doc_id', 'document_title', 'heading_path', 'source_path',
        'domain', 'issuing_institution', 'document_type',
        'status_hukum', 'effective_date', 'publication_year',
    )}


def generate(settings, question, hits):
    if not hits:
        return {'response': NO_CONTEXT, 'sources': [], 'abstained': True,
                'citation': {'labels': [], 'valid': [], 'invalid': [], 'precision': 0.0,
                             'abstained': True, 'reason': 'no_context'}}

    from transformers import AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(settings['generator_tokenizer'])
    prompt = prompting.load_system_prompt()
    system = prompting.render_system_prompt(prompt, NO_CONTEXT)
    contexts = []
    sources = []

    budget = settings['num_ctx'] - settings['num_predict'] - 128
    for hit in hits:
        payload = hit['payload']
        source = source_info(payload)
        label = f'[S{len(sources) + 1}]'
        context = prompting.context_block(label, source, payload['content'])
        messages = prompting.build_messages(system, question, contexts + [context])
        size = len(tokenizer.apply_chat_template(messages, tokenize=True,
                                                 add_generation_prompt=True, return_dict=False))
        if size <= budget:
            contexts.append(context)
            sources.append({'label': label, **source})

    if not sources:
        raise ValueError('Tidak ada chunk yang muat dalam konteks Ollama. Periksa num_ctx atau panjang pertanyaan.')

    started = time.perf_counter()
    result = http(settings['ollama_url'].rstrip('/') + '/api/chat', {
        'model': settings['generator'], 'messages': prompting.build_messages(system, question, contexts),
        'stream': False,
        'options': {'temperature': 0, 'seed': 42, 'num_ctx': settings['num_ctx'],
                    'num_predict': settings['num_predict'], 'num_thread': settings['cpu_threads']},
    }, 'POST', timeout=1200)
    raw = re.sub(r'<think>.*?</think>', '', result['message']['content'], flags=re.S).strip()
    answer, citation = citations.finalize_answer(raw, sources, NO_CONTEXT)
    return {'response': answer, 'sources': sources, 'citation': citation,
            'abstained': citation['abstained'],
            'prompt': {key: prompt[key] for key in ('id', 'version', 'path', 'sha256')},
            'generator': settings['generator'],
            'done_reason': result.get('done_reason'), 'generation_seconds': time.perf_counter() - started}


def verify(settings, claim, hits, as_of=None, profile=None, prompt_version='v1', require_evidence=True):
    """Jalankan verifikasi klaim terstruktur (Use Case C) atas hasil retrieval."""
    normalized_date = verdict.normalize_as_of(as_of)
    if require_evidence and not hits:
        contract = verdict.default_contract(
            claim, normalized_date,
            abstain_reason='Tidak ada dokumen pendukung yang ditemukan dari retrieval.',
        )
        return {'contract': contract, 'sources': [], 'verification_meta': {
            'valid_json': True, 'grounded': True, 'dropped_evidence': 0, 'abstained': True,
        }}

    from transformers import AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(settings['generator_tokenizer'])
    prompt = prompting.load_system_prompt('verifier', prompt_version)
    system = prompt['text']
    contexts = []
    sources = []

    user_header = f'AS_OF: {normalized_date}\n'
    if profile:
        user_header += f'PROFIL_USAHA: {json.dumps(profile, ensure_ascii=False)}\n'

    def build_verify_messages(parts):
        context_text = '\n\n'.join(parts) if parts else '(Tidak ada konteks dokumen; B0/B1 mode)'
        return [
            {'role': 'system', 'content': system},
            {'role': 'user', 'content': f'{user_header}KONTEKS:\n{context_text}\n\nKLAIM:\n{claim}'},
        ]

    budget = settings['num_ctx'] - settings['num_predict'] - 128
    for hit in hits:
        payload = hit['payload']
        source = source_info(payload)
        label = f'[S{len(sources) + 1}]'
        context = prompting.context_block(label, source, payload['content'])
        size = len(tokenizer.apply_chat_template(
            build_verify_messages(contexts + [context]), tokenize=True,
            add_generation_prompt=True, return_dict=False,
        ))
        if size <= budget:
            contexts.append(context)
            sources.append({'label': label, **source})

    if require_evidence and not sources:
        raise ValueError('Tidak ada chunk yang muat dalam konteks Ollama. Periksa num_ctx atau panjang klaim.')

    started = time.perf_counter()
    result = http(settings['ollama_url'].rstrip('/') + '/api/chat', {
        'model': settings['generator'], 'messages': build_verify_messages(contexts),
        'stream': False,
        'options': {'temperature': 0, 'seed': 42, 'num_ctx': settings['num_ctx'],
                    'num_predict': settings['num_predict'], 'num_thread': settings['cpu_threads']},
    }, 'POST', timeout=1200)
    raw = result['message']['content']
    contract, meta = verdict.finalize_verification(
        raw, claim, normalized_date, sources, require_evidence=require_evidence,
    )
    return {'contract': contract, 'sources': sources, 'verification_meta': meta,
            'prompt': {key: prompt[key] for key in ('id', 'version', 'path', 'sha256')},
            'generator': settings['generator'],
            'done_reason': result.get('done_reason'), 'generation_seconds': time.perf_counter() - started}


def ask(args):
    settings = config(args)
    mode, _ = retrieval_settings(settings, args)
    no_retrieval = getattr(args, 'no_retrieval', False)
    if no_retrieval:
        hits, timing = [], {'retrieval_ms': 0.0}
    else:
        check_index(settings)
        model = embedder(settings) if mode != 'keyword' else None
        hits, timing = retrieve(settings, model, args.question, args)
    for rank, hit in enumerate(hits, 1):
        payload = hit['payload']
        score_details = ' '.join(
            f"{key}={hit[key]:.4f}" for key in ('dense_score', 'keyword_score') if key in hit
        )
        suffix = f", {score_details}" if score_details else ''
        print(f"\n[{rank}] {payload['chunk_id']} (score={hit['score']:.4f}{suffix})")
        print(payload.get('heading_path') or payload.get('document_title') or payload['doc_id'])
        if payload.get('source_path'):
            print(payload['source_path'])
        if not args.generate and not getattr(args, 'verify', False):
            print(payload['content'])
    if not hits and not no_retrieval:
        print('Tidak ada chunk yang cocok dengan filter atau ambang skor.')

    result = {'question': args.question, 'collection': collection_name(settings), 'mode': mode,
              'filter': get_filter(args), 'hits': hits, **timing}
    if getattr(args, 'verify', False):
        verified = verify(
            settings, args.question, hits,
            as_of=getattr(args, 'as_of', None),
            require_evidence=not no_retrieval,
        )
        result.update(verified)
        print('\nVERDICT:\n' + json.dumps(verified['contract'], ensure_ascii=False, indent=2))
    elif args.generate:
        result.update(generate(settings, args.question, hits))
        print('\nJAWABAN:\n' + result['response'])
        if result.get('abstained'):
            print(f"ABSTAIN: {result.get('citation', {}).get('reason')}")
        cited = set(citations.extract_labels(result['response']))
        for source in result['sources']:
            if source['label'] in cited:
                title = source['heading_path'] or source['document_title'] or source['doc_id']
                print(f"{source['label']} {title} ({source['chunk_id']})")
    path = OUTPUT / 'last_query.json'
    save(path, result)
    print(f'Tersimpan: {path.relative_to(ROOT)}')


def chunk_metrics(gold, hits, k):
    ranked = [hit['payload']['chunk_id'] for hit in hits[:k]]
    found = set(ranked) & gold
    return {'precision_at_k': len(found) / k, 'recall_at_k': len(found) / len(gold),
            'mrr_at_k': next((1 / rank for rank, id_ in enumerate(ranked, 1) if id_ in gold), 0),
            'hit_at_k': int(bool(found))}


def evaluate(args):
    settings = config(args)
    tests = load(args.dataset)
    chunks = load_chunks()
    if not isinstance(tests, list) or not tests:
        raise ValueError('Dataset evaluasi harus berupa array JSON tidak kosong.')
    for test in tests:
        if (not isinstance(test, dict) or not all(isinstance(test.get(key), str) and test[key].strip()
                for key in ('id', 'question', 'reference')) or not isinstance(test.get('relevant_chunk_ids'), list)
                or not test['relevant_chunk_ids'] or any(not isinstance(item, str) or item not in chunks
                                                        for item in test['relevant_chunk_ids'])):
            raise ValueError('Setiap contoh perlu id, question, reference, dan relevant_chunk_ids yang valid.')
    del chunks

    check_index(settings)
    mode, _ = retrieval_settings(settings, args)
    model = embedder(settings) if mode != 'keyword' else None
    rows = []
    for test in tests:
        hits, timing = retrieve(settings, model, test['question'], args)
        metrics = chunk_metrics(set(test['relevant_chunk_ids']), hits, args.k)
        row = {**test, 'metrics': metrics, **timing,
               'hits': [{**source_info(hit['payload']), 'score': hit['score']} for hit in hits]}
        if args.generate:
            row.update(generate(settings, test['question'], hits))
        rows.append(row)
    summary = {key: sum(row['metrics'][key] for row in rows) / len(rows) for key in rows[0]['metrics']}
    path = OUTPUT / time.strftime('eval_%Y%m%d_%H%M%S.json')
    save(path, {'collection': collection_name(settings), 'mode': mode, 'k': args.k,
                'summary': summary, 'results': rows})
    print(json.dumps(summary, indent=2))
    print(f'Tersimpan: {path.relative_to(ROOT)}')


def doctor(args):
    settings = config(args)
    failed = False
    for label, endpoint in [('Qdrant', settings['qdrant_url'].rstrip('/') + '/collections'),
                            ('Ollama', settings['ollama_url'].rstrip('/') + '/api/tags')]:
        try:
            result = http(endpoint, timeout=5)
            print(f'{label}: OK ({endpoint})')
            if label == 'Ollama' and not any(item['name'] == settings['generator'] for item in result['models']):
                print(f"  Model belum tersedia: docker compose exec ollama ollama pull {settings['generator']}")
        except (OSError, RuntimeError) as exc:
            print(f'{label}: {exc}', file=sys.stderr)
            failed = True
    return int(failed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for command in ('doctor', 'build', 'ask', 'evaluate'):
        cmd = sub.add_parser(command)
        if command != 'doctor':
            cmd.add_argument('--embedding', choices=EMBEDDINGS)
        if command == 'build':
            cmd.add_argument('--rebuild', action='store_true')
        if command == 'ask':
            cmd.add_argument('question')
        if command == 'evaluate':
            cmd.add_argument('--dataset', type=Path, default=ROOT / 'src/eval.json')
        if command in ('ask', 'evaluate'):
            cmd.add_argument('--k', type=int, default=5)
            cmd.add_argument('--mode', choices=RETRIEVAL_MODES,
                             help='Mode retrieval; default mengikuti src/config.json')
            cmd.add_argument('--topic', default='', help='Topik persis seperti metadata korpus')
            cmd.add_argument('--status-hukum', default='', help='Contoh: BERLAKU')
            cmd.add_argument('--domain', default='',
                             help='Domain: pajak, legalitas, ketenagakerjaan, pembiayaan, bpom, ekspor, halal, administrasi, pangan')
            cmd.add_argument('--instansi', default='', help='Bagian nama instansi penerbit')
            cmd.add_argument('--tahun', default='', help='Tahun terbit dokumen, format YYYY')
            cmd.add_argument('--min-score', type=float, help='Ambang skor cosine, opsional')
            cmd.add_argument('--generate', action='store_true')
        if command == 'ask':
            cmd.add_argument('--verify', action='store_true', help='Keluarkan kontrak JSON Use Case C')
            cmd.add_argument('--as-of', default=None, help='Tanggal acuan verifikasi (YYYY-MM-DD)')
            cmd.add_argument('--no-retrieval', action='store_true', help='Mode B0 tanpa retrieval')
    args = parser.parse_args()
    if hasattr(args, 'k') and args.k < 1:
        parser.error('--k minimal 1')
    if getattr(args, 'min_score', None) is not None and not -1 <= args.min_score <= 1:
        parser.error('--min-score harus antara -1 dan 1')
    if args.command == 'ask' and not args.question.strip():
        parser.error('Pertanyaan tidak boleh kosong')
    try:
        return {'doctor': doctor, 'build': build, 'ask': ask, 'evaluate': evaluate}[args.command](args) or 0
    except (OSError, ValueError, ImportError, RuntimeError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
