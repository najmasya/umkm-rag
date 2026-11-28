"""Fusi peringkat dense dan keyword dengan reciprocal rank fusion."""
import time


def reciprocal_rank_fusion(dense_hits, keyword_hits, limit, rrf_k=60, dense_weight=1.0, keyword_weight=1.0):
    started = time.perf_counter()
    merged = {}

    def add(hits, source, weight):
        for rank, hit in enumerate(hits, 1):
            payload = hit.get('payload') or {}
            chunk_id = payload.get('chunk_id') or hit.get('chunk_id')
            if not chunk_id:
                continue
            item = merged.setdefault(chunk_id, {
                'payload': payload,
                'score': 0.0,
                'retrieval_sources': [],
            })
            item['score'] += weight / (rrf_k + rank)
            item['rrf_score'] = item['score']
            if source not in item['retrieval_sources']:
                item['retrieval_sources'].append(source)
            item[f'{source}_score'] = hit.get(f'{source}_score', hit.get('score'))
            item['chunk_id'] = chunk_id
            item['doc_id'] = payload.get('doc_id')

    add(dense_hits, 'dense', dense_weight)
    add(keyword_hits, 'keyword', keyword_weight)
    ordered = sorted(merged.values(), key=lambda item: item['score'], reverse=True)[:limit]
    return ordered, {'fusion_ms': (time.perf_counter() - started) * 1000}
