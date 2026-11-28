"""Tipe hasil retrieval yang dipakai lintas modul."""
from typing import TypedDict

RETRIEVAL_MODES = ('dense', 'keyword', 'hybrid')


class Hit(TypedDict, total=False):
    payload: dict
    score: float
    chunk_id: str
    doc_id: str
    dense_score: float
    keyword_score: float
    rrf_score: float
    retrieval_sources: list[str]


def make_hit(payload, score, source, **fields):
    return {
        'payload': payload,
        'score': float(score),
        'chunk_id': payload.get('chunk_id'),
        'doc_id': payload.get('doc_id'),
        f'{source}_score': float(score),
        'retrieval_sources': [source],
        **fields,
    }
