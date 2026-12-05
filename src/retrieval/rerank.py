"""Fusi tingkat dokumen dan diversifikasi chunk hasil retrieval."""
import time
from collections import defaultdict

PRIMARY_TYPES = ('peraturan', 'undang-undang', 'keputusan', 'lampiran peraturan')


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
