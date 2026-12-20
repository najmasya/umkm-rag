"""Pencarian semantik dense pada koleksi Qdrant."""
import time

from src.retrieval.types import make_hit


def search(model, question, limit, http, collection_url, query_filter=None, min_score=None):
    started = time.perf_counter()
    query = 'query: ' + question
    if len(model.tokenizer.encode(query, truncation=False, verbose=False)) > model.max_seq_length:
        raise ValueError('Pertanyaan melebihi batas token model embedding.')
    vector = model.encode(query, normalize_embeddings=True).tolist()
    timing = {'query_embedding_ms': (time.perf_counter() - started) * 1000}

    body = {'query': vector, 'limit': limit, 'with_payload': True}
    if query_filter:
        body['filter'] = query_filter
    if min_score is not None:
        body['score_threshold'] = min_score

    started = time.perf_counter()
    result = http(collection_url + '/points/query', body, 'POST')['result']['points']
    timing['qdrant_ms'] = (time.perf_counter() - started) * 1000
    timing['dense_ms'] = timing['query_embedding_ms'] + timing['qdrant_ms']
    hits = [make_hit(point['payload'], point['score'], 'dense') for point in result]
    return hits, timing
