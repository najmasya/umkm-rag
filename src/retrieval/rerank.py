"""Fusi tingkat dokumen, reranking passage terhadap query, dan diversifikasi chunk hasil retrieval."""
import os
import re
import time
from collections import defaultdict
from functools import lru_cache

PRIMARY_TYPES = ('peraturan', 'undang-undang', 'keputusan', 'lampiran peraturan')
_STOPWORDS = {
    'yang', 'dan', 'atau', 'untuk', 'dengan', 'dari', 'pada', 'dalam', 'atas', 'tentang',
    'adalah', 'akan', 'oleh', 'para', 'serta', 'sebagai', 'ini', 'itu', 'berapa', 'apakah',
    'bagaimana', 'kapan', 'siapa', 'apa', 'saja', 'jika', 'bila', 'dapat', 'bagi',
}
_PASAL_RE = re.compile(r'\bpasal\s+(\d+[a-z]?)\b', re.I)
_REG_NUM_RE = re.compile(r'\b(?:nomor|no\.?)\s*(\d+)\s*tahun\s*(20\d{2}|19\d{2})\b', re.I)


@lru_cache(maxsize=1)
def _cross_encoder(model_name: str):
    from sentence_transformers import CrossEncoder
    return CrossEncoder(model_name)


def _doc_id(hit):
    return hit.get('doc_id') or (hit.get('payload') or {}).get('doc_id')


def _chunk_id(hit):
    return hit.get('chunk_id') or (hit.get('payload') or {}).get('chunk_id')


def _score(hit, key):
    value = hit.get(key)
    if value is None:
        value = hit.get('score')
    return float(value or 0.0)


def _aggregate(hits, key, aggregation):
    values = defaultdict(list)
    for hit in hits:
        doc_id = _doc_id(hit)
        if doc_id:
            values[doc_id].append(_score(hit, key))
    if aggregation == 'sum2':
        return {doc_id: sum(sorted(scores, reverse=True)[:2])
                for doc_id, scores in values.items()}
    if aggregation == 'sum':
        return {doc_id: sum(scores) for doc_id, scores in values.items()}
    if aggregation == 'mean':
        return {doc_id: sum(scores) / len(scores) for doc_id, scores in values.items()}
    return {doc_id: max(scores) for doc_id, scores in values.items()}


def is_primary_document(document):
    doc_type = str((document or {}).get('document_type') or '').casefold()
    return any(keyword in doc_type for keyword in PRIMARY_TYPES)


def diversify(hits, limit, max_per_doc=1):
    if not max_per_doc or max_per_doc < 1:
        return list(hits[:limit])
    counts = defaultdict(int)
    ordered = []
    for hit in hits:
        doc_id = _doc_id(hit) or _chunk_id(hit) or id(hit)
        if counts[doc_id] >= max_per_doc:
            continue
        counts[doc_id] += 1
        ordered.append(hit)
        if len(ordered) >= limit:
            break
    return ordered


def _candidates(dense_hits, keyword_hits):
    candidates = {}
    for source, hits, key in (
        ('dense', dense_hits, 'dense_score'),
        ('keyword', keyword_hits, 'keyword_score'),
    ):
        for hit in hits:
            chunk_id = _chunk_id(hit)
            if not chunk_id:
                continue
            item = candidates.setdefault(chunk_id, {
                'chunk_id': chunk_id,
                'doc_id': _doc_id(hit),
                'payload': hit.get('payload') or {},
                'dense_score': 0.0,
                'keyword_score': 0.0,
                'retrieval_sources': [],
            })
            item[key] = max(item[key], _score(hit, key))
            if source not in item['retrieval_sources']:
                item['retrieval_sources'].append(source)
    return candidates


def fuse_documents(dense_hits, keyword_hits, limit, dense_weight=1.0, keyword_weight=1.0,
                   aggregation='sum2', documents=None, primary_boost=1.0, max_per_doc=1):
    started = time.perf_counter()
    max_per_doc = max(1, int(max_per_doc or 1))
    dense_scores = _aggregate(dense_hits, 'dense_score', aggregation)
    keyword_scores = _aggregate(keyword_hits, 'keyword_score', aggregation)
    dense_max = max(dense_scores.values(), default=0.0) or 1.0
    keyword_max = max(keyword_scores.values(), default=0.0) or 1.0

    fused = {}
    for doc_id in set(dense_scores) | set(keyword_scores):
        score = dense_weight * dense_scores.get(doc_id, 0.0) / dense_max
        score += keyword_weight * keyword_scores.get(doc_id, 0.0) / keyword_max
        if primary_boost != 1.0 and is_primary_document((documents or {}).get(doc_id, {})):
            score *= primary_boost
        fused[doc_id] = score

    candidates = _candidates(dense_hits, keyword_hits)
    counts = defaultdict(int)
    used = set()
    ordered = []
    for doc_id in sorted(fused, key=lambda item: (-fused[item], item)):
        while counts[doc_id] < max_per_doc and len(ordered) < limit:
            available = [item for item in candidates.values()
                         if item['doc_id'] == doc_id and item['chunk_id'] not in used]
            if not available:
                break
            item = max(available, key=lambda value: (
                dense_weight * value['dense_score'] / dense_max
                + keyword_weight * value['keyword_score'] / keyword_max
            ))
            chunk_score = (
                dense_weight * item['dense_score'] / dense_max
                + keyword_weight * item['keyword_score'] / keyword_max
            )
            used.add(item['chunk_id'])
            counts[doc_id] += 1
            ordered.append({
                **item,
                'score': fused[doc_id],
                'chunk_score': chunk_score,
                'doc_score': fused[doc_id],
                'doc_dense_score': dense_scores.get(doc_id, 0.0),
                'doc_keyword_score': keyword_scores.get(doc_id, 0.0),
            })
        if len(ordered) >= limit:
            break
    return ordered, {'fusion_ms': (time.perf_counter() - started) * 1000}


def _query_features(question: str):
    q_low = (question or '').lower()
    tokens = [w for w in re.findall(r'[a-z0-9]+', q_low) if len(w) >= 3 and w not in _STOPWORDS]
    bigrams = {f'{tokens[i]} {tokens[i + 1]}' for i in range(len(tokens) - 1)}
    pasals = {m.group(1).lower() for m in _PASAL_RE.finditer(q_low)}
    reg_nums = {(m.group(1), m.group(2)) for m in _REG_NUM_RE.finditer(q_low)}
    years = set(re.findall(r'\b(?:19|20)\d{2}\b', q_low))
    return q_low, tokens, bigrams, pasals, reg_nums, years


def _passage_rerank_bonus(query_feats, payload: dict) -> float:
    q_low, q_tokens, q_bigrams, q_pasals, q_regs, q_years = query_feats
    if not q_tokens:
        return 0.0
    title = str(payload.get('document_title') or '').lower()
    heading = str(payload.get('heading_path') or '').lower()
    content = str(payload.get('content') or '').lower()
    full_text = f'{title} {heading} {content}'

    matched_tokens = sum(1 for t in set(q_tokens) if t in full_text)
    cov = matched_tokens / max(1, len(set(q_tokens)))

    heading_hits = sum(1 for t in set(q_tokens) if t in heading or t in title)
    heading_cov = heading_hits / max(1, len(set(q_tokens)))

    bigram_cov = (
        sum(1 for bg in q_bigrams if bg in full_text) / len(q_bigrams)
        if q_bigrams else 0.0
    )

    bonus = 0.35 * cov + 0.20 * heading_cov + 0.25 * bigram_cov

    if q_pasals:
        if any(re.search(rf'\bpasal\s+{re.escape(p)}\b', heading) for p in q_pasals):
            bonus += 0.35
        elif any(re.search(rf'\bpasal\s+{re.escape(p)}\b', content[:300]) for p in q_pasals):
            bonus += 0.20

    if q_regs:
        for num, yr in q_regs:
            if num in title and yr in title:
                bonus += 0.30
                break

    if q_years and payload.get('publication_year'):
        if str(payload.get('publication_year')) in q_years:
            bonus += 0.10

    # Penalti ringan untuk penjelasan kosong "Cukup jelas" atau konsiderans pembuka jika tidak ditanyakan
    stripped = re.sub(r'\s+', ' ', content).strip()
    if stripped.endswith('cukup jelas.') and len(stripped) < 180:
        bonus -= 0.45
    if ('### menimbang' in content or '### mengingat' in content) and 'menimbang' not in q_low:
        bonus -= 0.15

    return bonus


def rerank_passages(question, dense_hits, keyword_hits, limit, dense_weight=1.0, keyword_weight=1.0,
                    aggregation='sum2', documents=None, primary_boost=1.1, max_per_doc=3):
    """Fusi hybrid + reranking level passage terhadap pertanyaan (untuk B3 & A2-hybrid-rerank)."""
    pool_size = max(limit * 4, 32)
    fused_pool, fusion_timing = fuse_documents(
        dense_hits, keyword_hits, pool_size,
        dense_weight=dense_weight,
        keyword_weight=keyword_weight,
        aggregation=aggregation,
        documents=documents,
        primary_boost=primary_boost,
        max_per_doc=max(max_per_doc + 2, 4),
    )
    if not fused_pool:
        return [], {**fusion_timing, 'rerank_ms': 0.0}

    started = time.perf_counter()
    ce_model_name = os.environ.get('UMKM_RERANKER_MODEL', '').strip()
    if ce_model_name:
        ce = _cross_encoder(ce_model_name)
        pairs = [
            (
                question,
                f"{(item.get('payload') or {}).get('heading_path') or ''}\n"
                f"{((item.get('payload') or {}).get('content') or '')[:1200]}",
            )
            for item in fused_pool
        ]
        ce_scores = ce.predict(pairs, show_progress_bar=False)
        rescored = []
        for item, ce_val in zip(fused_pool, ce_scores):
            rerank_score = float(ce_val)
            rescored.append({**item, 'rerank_score': rerank_score, 'score': rerank_score})
    else:
        q_feats = _query_features(question)
        max_base = max((item.get('score', 0.0) for item in fused_pool), default=1.0) or 1.0
        rescored = []
        for item in fused_pool:
            payload = item.get('payload') or {}
            base_norm = 0.55 * (item.get('score', 0.0) / max_base) + 0.45 * (item.get('chunk_score', 0.0) / max_base)
            bonus = _passage_rerank_bonus(q_feats, payload)
            rerank_score = base_norm + bonus
            rescored.append({**item, 'rerank_score': rerank_score, 'score': rerank_score})

    rescored.sort(key=lambda x: (-x['score'], -x.get('chunk_score', 0.0), x.get('chunk_id') or ''))
    final = diversify(rescored, limit, max_per_doc=max_per_doc)
    rerank_ms = (time.perf_counter() - started) * 1000
    return final, {**fusion_timing, 'rerank_ms': rerank_ms}
