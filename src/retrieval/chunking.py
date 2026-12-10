"""Strategi chunking untuk Ablation A1: fixed vs heading_aware vs hierarchical.

- `heading_aware`: memakai `extracted/jsonl/corpus_chunks.jsonl` (pemotongan berbasis BAB/Pasal
  dari `LegalStructureParser`, sesuai koleksi snapshot Qdrant `umkm_chunks_multilingual-e5-small`).
- `fixed`: jendela kata tetap (`chunk_words=320`, `overlap_words=50`) lintas dokumen tanpa
  memperhatikan batas heading BAB/Pasal dan tanpa pengayaan jalur pasal pada `heading_path`.
- `hierarchical`: indeks dua tingkat (Parent = Pasal/Bagian utuh, Child = Ayat/butir rincian);
  pencarian mencocokkan Parent maupun Child, dan Child menyimpan `parent_chunk_id` untuk ekspansi konteks.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

from src.retrieval import dense, keyword

ROOT = Path(__file__).resolve().parents[2]
JSONL_DIR = ROOT / 'extracted' / 'jsonl'
STRATEGIES = ('fixed', 'heading_aware', 'hierarchical')

PATHS = {
    'heading_aware': JSONL_DIR / 'corpus_chunks.jsonl',
    'fixed': JSONL_DIR / 'corpus_chunks_fixed.jsonl',
    'hierarchical': JSONL_DIR / 'corpus_chunks_hierarchical.jsonl',
}
MANIFEST_PATH = JSONL_DIR / 'chunking_manifest.json'

FIXED_WORDS = 320
FIXED_OVERLAP = 50
HIER_MIN_WORDS_TO_SPLIT = 85
HIER_CHILD_TARGET_WORDS = 110

_AYAT_SPLIT = re.compile(
    r'\n(?=\s*(?:\(\s*\d+\s*\)|[a-z]\.\s+|\d+\.\s+|###+\s+|Pasal\s+\d+))',
    re.I,
)
_HEADING_MARK = re.compile(r'^\s*#{1,6}\s*', re.M)
_TOKEN_RE = re.compile(r'[a-z0-9]{3,}')

# Cache vektor per-(embedding_model, strategy) agar evaluasi multi-query & multi-repeat cepat di CPU
_VECTOR_CACHE: dict[tuple[str, str], dict[str, list[float]]] = defaultdict(dict)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def _content_tokens(text: str) -> set[str]:
    return set(_TOKEN_RE.findall((text or '').lower()))


def _load_jsonl(path: Path) -> list[dict]:
    items = []
    with path.open(encoding='utf-8-sig') as stream:
        for line in stream:
            if line.strip():
                items.append(json.loads(line))
    return items


def _save_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8') as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + '\n')


def build_fixed_chunks(base_chunks: list[dict], chunk_words: int = FIXED_WORDS,
                       overlap_words: int = FIXED_OVERLAP) -> list[dict]:
    """Potong ulang tiap dokumen dengan jendela ukuran tetap tanpa memperhatikan batas Pasal/BAB."""
    by_doc: dict[str, list[dict]] = defaultdict(list)
    for chunk in base_chunks:
        by_doc[chunk['doc_id']].append(chunk)

    out: list[dict] = []
    step = max(1, chunk_words - overlap_words)

    for doc_id, doc_chunks in by_doc.items():
        meta = doc_chunks[0]
        doc_title = meta.get('document_title') or doc_id
        # Simpan token tiap base chunk di dokumen ini untuk pemetaan evaluasi qrels lintas strategi
        base_tokens = [(c['chunk_id'], _content_tokens(c['content'])) for c in doc_chunks]

        plain_parts = [_HEADING_MARK.sub('', c['content']).strip() for c in doc_chunks if c.get('content')]
        words = '\n\n'.join(plain_parts).split()
        if not words:
            continue

        idx = 1
        start = 0
        while start < len(words):
            window_words = words[start:start + chunk_words]
            if not window_words:
                break
            content = ' '.join(window_words)
            win_tokens = _content_tokens(content)

            mapped = []
            if win_tokens:
                for base_id, b_toks in base_tokens:
                    if not b_toks:
                        continue
                    shared = len(win_tokens & b_toks)
                    # Hitung terpetakan bila >= 45% isi base chunk tercakup, atau >= 60% isi window berasal dari pasal panjang tsb
                    if (shared / len(b_toks)) >= 0.45 or (shared / len(win_tokens)) >= 0.60:
                        mapped.append(base_id)

            out.append({
                'chunk_id': f'{doc_id}_FX{idx:04d}',
                'doc_id': doc_id,
                'document_title': doc_title,
                'heading_path': doc_title,  # fixed chunking tidak memakai pelacakan hierarki BAB > Pasal
                'content': content,
                'token_estimate': len(window_words),
                'chunk_strategy': 'fixed',
                'base_chunk_ids': mapped,
                'topic': meta.get('topic'),
                'status_hukum': meta.get('status_hukum', 'BERLAKU'),
                'effective_date': meta.get('effective_date'),
                'publication_year': meta.get('publication_year'),
                'source_path': meta.get('source_path'),
            })
            idx += 1
            if start + chunk_words >= len(words):
                break
            start += step
    return out


def _split_clauses(text: str, target_words: int = HIER_CHILD_TARGET_WORDS) -> list[str]:
    raw_parts = [p.strip() for p in _AYAT_SPLIT.split(text) if p and p.strip()]
    if len(raw_parts) <= 1:
        raw_parts = [p.strip() for p in text.split('\n\n') if p.strip()]
    if len(raw_parts) <= 1:
        words = text.split()
        if len(words) <= target_words * 1.4:
            return []
        step = max(40, target_words - 20)
        return [' '.join(words[i:i + target_words]) for i in range(0, len(words), step)]

    # Pisahkan baris heading pasal pertama agar melekat sebagai konteks pembuka tiap child
    header = ''
    first_lines = raw_parts[0].splitlines()
    if first_lines and first_lines[0].lstrip().startswith('#') and len(first_lines[0].split()) <= 12:
        header = first_lines[0].strip()

    children: list[str] = []
    buf: list[str] = []
    buf_words = 0
    for part in raw_parts:
        pw = len(part.split())
        if buf and buf_words + pw > target_words:
            chunk_txt = '\n'.join(buf).strip()
            if header and not chunk_txt.startswith(header):
                chunk_txt = f'{header}\n{chunk_txt}'
            children.append(chunk_txt)
            buf = [part]
            buf_words = pw
        else:
            buf.append(part)
            buf_words += pw
    if buf:
        chunk_txt = '\n'.join(buf).strip()
        if header and not chunk_txt.startswith(header):
            chunk_txt = f'{header}\n{chunk_txt}'
        children.append(chunk_txt)
    return children if len(children) >= 2 else []


def build_hierarchical_chunks(base_chunks: list[dict]) -> list[dict]:
    """Bangun indeks hierarkis Parent (Pasal/Bagian) + Child (Ayat/Butir) dengan tautan parent_chunk_id."""
    out: list[dict] = []
    for base in base_chunks:
        cid = base['chunk_id']
        content = base.get('content') or ''
        words = content.split()
        parent = {
            **base,
            'chunk_id': cid,
            'token_estimate': base.get('token_estimate') or len(words),
            'chunk_strategy': 'hierarchical',
            'hierarchy_level': 'parent',
            'parent_chunk_id': None,
            'base_chunk_ids': [cid],
        }
        out.append(parent)

        if len(words) >= HIER_MIN_WORDS_TO_SPLIT:
            clauses = _split_clauses(content)
            for sub_idx, clause in enumerate(clauses, 1):
                c_words = clause.split()
                if len(c_words) < 12:
                    continue
                out.append({
                    **base,
                    'chunk_id': f'{cid}_H{sub_idx:02d}',
                    'heading_path': f"{base.get('heading_path') or base.get('document_title') or base['doc_id']} > Butir {sub_idx}",
                    'content': clause,
                    'token_estimate': len(c_words),
                    'chunk_strategy': 'hierarchical',
                    'hierarchy_level': 'child',
                    'parent_chunk_id': cid,
                    'base_chunk_ids': [cid],
                })
    return out


def _strategy_stats(strategy: str, chunks: list[dict], path: Path) -> dict:
    file_mb = round(path.stat().st_size / (1024 * 1024), 3) if path.is_file() else 0.0
    vector_mb = round((len(chunks) * 384 * 4) / (1024 * 1024), 3)
    total_words = sum(int(c.get('token_estimate') or len((c.get('content') or '').split())) for c in chunks)
    return {
        'strategy': strategy,
        'path': str(path.relative_to(ROOT)).replace('\\', '/'),
        'chunks': len(chunks),
        'avg_words': round(total_words / max(1, len(chunks)), 1),
        'jsonl_size_mb': file_mb,
        'vector_size_mb': vector_mb,
        'index_size_mb': round(file_mb + vector_mb, 3),
        'sha256': _sha256(path) if path.is_file() else None,
    }


def ensure_built(force: bool = False) -> dict:
    """Pastikan file JSONL untuk ketiga strategi chunking A1 beserta manifest-nya tersedia."""
    base_path = PATHS['heading_aware']
    if not base_path.is_file():
        raise FileNotFoundError(f'Korpus dasar tidak ditemukan: {base_path}')

    need_fixed = force or not PATHS['fixed'].is_file()
    need_hier = force or not PATHS['hierarchical'].is_file()
    need_manifest = force or not MANIFEST_PATH.is_file()

    if not (need_fixed or need_hier or need_manifest):
        return json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))

    base_chunks = _load_jsonl(base_path)
    if need_fixed:
        fixed_chunks = build_fixed_chunks(base_chunks)
        _save_jsonl(PATHS['fixed'], fixed_chunks)
    else:
        fixed_chunks = _load_jsonl(PATHS['fixed'])

    if need_hier:
        hier_chunks = build_hierarchical_chunks(base_chunks)
        _save_jsonl(PATHS['hierarchical'], hier_chunks)
    else:
        hier_chunks = _load_jsonl(PATHS['hierarchical'])

    manifest = {
        'generated_at': time.strftime('%Y-%m-%dT%H:%M:%S'),
        'base_corpus_sha256': _sha256(base_path),
        'strategies': {
            'fixed': _strategy_stats('fixed', fixed_chunks, PATHS['fixed']),
            'heading_aware': _strategy_stats('heading_aware', base_chunks, base_path),
            'hierarchical': _strategy_stats('hierarchical', hier_chunks, PATHS['hierarchical']),
        },
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    load_strategy_chunks.cache_clear()
    bm25_for.cache_clear()
    chunks_by_doc.cache_clear()
    return manifest


def is_ready(strategy: str) -> bool:
    if strategy not in STRATEGIES:
        return False
    return PATHS[strategy].is_file()


def index_stats(strategy: str) -> dict:
    strategy = strategy if strategy in STRATEGIES else 'heading_aware'
    if MANIFEST_PATH.is_file():
        data = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))
        info = (data.get('strategies') or {}).get(strategy)
        if info:
            return info
    path = PATHS[strategy]
    if not path.is_file():
        return {'strategy': strategy, 'chunks': 0, 'index_size_mb': 0.0}
    chunks = load_strategy_chunks(strategy)
    return _strategy_stats(strategy, list(chunks.values()), path)


@lru_cache(maxsize=3)
def load_strategy_chunks(strategy: str) -> dict[str, dict]:
    if strategy not in STRATEGIES:
        raise ValueError(f'Strategi chunking tidak dikenal: {strategy}')
    path = PATHS[strategy]
    if not path.is_file():
        ensure_built()
    chunks: dict[str, dict] = {}
    with path.open(encoding='utf-8-sig') as stream:
        for line in stream:
            if not line.strip():
                continue
            item = json.loads(line)
            if 'base_chunk_ids' not in item:
                item['base_chunk_ids'] = [item['chunk_id']]
            chunks[item['chunk_id']] = item
    return chunks


@lru_cache(maxsize=3)
def chunks_by_doc(strategy: str) -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for item in load_strategy_chunks(strategy).values():
        grouped[item['doc_id']].append(item)
    return dict(grouped)


@lru_cache(maxsize=3)
def bm25_for(strategy: str) -> keyword.BM25Index:
    return keyword.BM25Index.from_chunks(load_strategy_chunks(strategy).values())


def base_chunks_of(chunk_id: str, strategy: str | None = None) -> list[str]:
    """Petakan chunk_id dari strategi apa pun ke daftar base chunk_id (DOC-xxx_Cyyyy) untuk evaluasi qrels."""
    if not chunk_id:
        return []
    if '_FX' not in chunk_id and '_H' not in chunk_id:
        return [chunk_id]
    if '_H' in chunk_id and '_FX' not in chunk_id:
        return [chunk_id.rsplit('_H', 1)[0]]
    target_strategies = [strategy] if strategy in ('fixed', 'hierarchical') else ['fixed', 'hierarchical']
    for strat in target_strategies:
        if PATHS[strat].is_file():
            item = load_strategy_chunks(strat).get(chunk_id)
            if item is not None:
                return list(item.get('base_chunk_ids') or [])
    return []


def expand_for_context(hit: dict, strategy: str) -> dict:
    """Pada strategi hierarchical, perluas Child chunk yang terpilih menjadi konteks Parent Pasal-nya."""
    if strategy != 'hierarchical':
        return hit
    payload = hit.get('payload') or {}
    parent_id = payload.get('parent_chunk_id')
    if not parent_id:
        return hit
    parent = load_strategy_chunks('hierarchical').get(parent_id)
    if not parent:
        return hit
    expanded_payload = {
        **parent,
        'matched_child_id': payload.get('chunk_id'),
        'heading_path': payload.get('heading_path') or parent.get('heading_path'),
    }
    return {
        **hit,
        'chunk_id': parent['chunk_id'],
        'payload': expanded_payload,
    }


def collection_name_for(settings: dict, strategy: str) -> str:
    suffix = settings['embedding'].rsplit('/', 1)[-1]
    if strategy == 'heading_aware':
        return f'umkm_chunks_{suffix}'
    return f'umkm_chunks_{strategy}_{suffix}'


def _has_qdrant_collection(http_fn, qdrant_url: str, name: str) -> bool:
    try:
        res = http_fn(qdrant_url.rstrip('/') + '/collections')
        cols = (res.get('result') or {}).get('collections') or []
        return any(c.get('name') == name for c in cols)
    except Exception:  # noqa: BLE001
        return False


def dense_search_strategy(strategy: str, settings: dict, model, question: str, candidates: int,
                          http_fn, query_filter, allowed_doc_ids, chunk_filter, min_score=None):
    """Dense search E5 untuk strategi chunking `fixed`, `heading_aware`, atau `hierarchical`.

    - Bila koleksi Qdrant spesifik strategi tersedia (termasuk `heading_aware` default), query langsung ke Qdrant.
    - Bila hanya snapshot utama `umkm_chunks_multilingual-e5-small` yang tersedia di Qdrant, lakukan
      two-stage exact E5 scoring: ambil kandidat dokumen dari Qdrant + BM25 strategi terkait, lalu hitung
      skor cosine embedding `multilingual-e5-small` eksak pada teks chunk strategi tersebut (dengan cache vektor).
    """
    qdrant_base = settings['qdrant_url'].rstrip('/')
    target_col = collection_name_for(settings, strategy)
    if strategy == 'heading_aware' or _has_qdrant_collection(http_fn, qdrant_base, target_col):
        url = f'{qdrant_base}/collections/{target_col}'
        return dense.search(model, question, candidates, http_fn, url, query_filter, min_score)

    # Two-stage exact dense search di atas snapshot Qdrant utama tanpa wajib rebuild 4 jam di CPU
    base_url = f"{qdrant_base}/collections/{collection_name_for(settings, 'heading_aware')}"
    seed_hits, base_timing = dense.search(
        model, question, max(candidates, 150), http_fn, base_url, query_filter, None
    )
    started = time.perf_counter()
    cand_docs = []
    seen_docs = set()
    for hit in seed_hits:
        did = hit.get('doc_id') or (hit.get('payload') or {}).get('doc_id')
        if did and did not in seen_docs and (allowed_doc_ids is None or did in allowed_doc_ids):
            seen_docs.add(did)
            cand_docs.append(did)
            if len(cand_docs) >= 35:
                break

    # Tambahkan top dokumen dari BM25 strategi ini agar chunk dengan kata kunci spesifik tidak terlewat
    bm25_hits, _ = bm25_for(strategy).search(question, 60, allowed_doc_ids, chunk_filter)
    for hit in bm25_hits:
        did = hit.get('doc_id') or (hit.get('payload') or {}).get('doc_id')
        if did and did not in seen_docs and (allowed_doc_ids is None or did in allowed_doc_ids):
            seen_docs.add(did)
            cand_docs.append(did)
            if len(cand_docs) >= 50:
                break

    by_doc = chunks_by_doc(strategy)
    pool = []
    for did in cand_docs:
        for ch in by_doc.get(did, ()):
            if chunk_filter is None or chunk_filter(ch):
                pool.append(ch)

    if not pool:
        return [], {
            'query_embedding_ms': base_timing.get('query_embedding_ms', 0.0),
            'dense_ms': base_timing.get('dense_ms', 0.0) + (time.perf_counter() - started) * 1000,
        }

    q_vec = model.encode(['query: ' + question], normalize_embeddings=True, show_progress_bar=False)[0]
    cache_key = (settings['embedding'], strategy)
    vec_cache = _VECTOR_CACHE[cache_key]
    missing = [ch for ch in pool if ch['chunk_id'] not in vec_cache]
    if missing:
        texts = ['passage: ' + ch['content'][:2000] for ch in missing]
        encoded = model.encode(
            texts,
            batch_size=int(settings.get('embedding_batch_size', 32)),
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        for ch, vec in zip(missing, encoded):
            vec_cache[ch['chunk_id']] = vec

    scored = []
    for ch in pool:
        c_vec = vec_cache[ch['chunk_id']]
        score = float((q_vec * c_vec).sum())
        if min_score is not None and score < min_score:
            continue
        scored.append({
            'id': ch['chunk_id'],
            'chunk_id': ch['chunk_id'],
            'doc_id': ch['doc_id'],
            'score': score,
            'dense_score': score,
            'payload': ch,
            'retrieval_sources': ['dense'],
        })
    scored.sort(key=lambda item: item['score'], reverse=True)
    return scored[:candidates], {
        'query_embedding_ms': base_timing.get('query_embedding_ms', 0.0),
        'dense_ms': base_timing.get('dense_ms', 0.0) + (time.perf_counter() - started) * 1000,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description='Bangun indeks JSONL strategi chunking A1 (fixed, heading_aware, hierarchical).')
    parser.add_argument('--force', action='store_true', help='Bangun ulang meskipun file sudah ada')
    args = parser.parse_args(argv)
    manifest = ensure_built(force=args.force)
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
