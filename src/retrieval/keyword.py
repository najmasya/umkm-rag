"""Pencarian keyword BM25 atas chunk korpus."""
import re
import time

import numpy as np
from rank_bm25 import BM25Okapi

from src.retrieval.types import make_hit

TOKEN = re.compile(r'[a-z0-9]+')


def tokenize(text):
    return TOKEN.findall(str(text or '').casefold())


class BM25Index:
    def __init__(self, chunks):
        self.chunks = list(chunks)
        corpus = [
            tokenize(' '.join(str(chunk.get(key) or '') for key in ('document_title', 'heading_path', 'content')))
            for chunk in self.chunks
        ]
        self.bm25 = BM25Okapi(corpus) if corpus else None

    @classmethod
    def from_chunks(cls, chunks):
        return cls(chunks)

    def search(self, question, limit, allowed_doc_ids=None, chunk_filter=None):
        started = time.perf_counter()
        if limit < 1 or not self.chunks or self.bm25 is None:
            return [], {'keyword_ms': 0}
        tokens = tokenize(question)
        if not tokens:
            return [], {'keyword_ms': (time.perf_counter() - started) * 1000}

        scores = np.asarray(self.bm25.get_scores(tokens), dtype=float)
        if allowed_doc_ids is not None or chunk_filter is not None:
            mask = np.fromiter(
                (
                    (allowed_doc_ids is None or chunk.get('doc_id') in allowed_doc_ids)
                    and (chunk_filter is None or chunk_filter(chunk))
                    for chunk in self.chunks
                ),
                dtype=bool,
                count=len(self.chunks),
            )
            scores = np.where(mask, scores, -np.inf)

        hits = []
        for index in np.argsort(scores)[::-1]:
            score = float(scores[index])
            if score <= 0 or len(hits) >= limit:
                break
            hits.append(make_hit(self.chunks[index], score, 'keyword'))
        return hits, {'keyword_ms': (time.perf_counter() - started) * 1000}
