"""Metrik retrieval dan verdict (ProjectPlan v0.2 Bagian 11)."""
import math
import statistics

VERDICTS = ('SUPPORTED', 'REFUTED', 'NOT_ENOUGH_EVIDENCE')


def mean(values):
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def std(values):
    values = [v for v in values if v is not None]
    return statistics.pstdev(values) if len(values) > 1 else 0.0 if values else None


def percentile(values, q):
    values = sorted(v for v in values if v is not None)
    if not values:
        return None
    index = min(len(values) - 1, math.ceil(q * len(values)) - 1)
    return values[max(index, 0)]


def _rank_metrics(gold, ranked, prefix):
    out = {}
    for k in (5, 10):
        found = len(set(ranked[:k]) & gold)
        out[f'{prefix}recall@{k}'] = found / len(gold)
        out[f'{prefix}precision@{k}'] = found / k
        out[f'{prefix}hit@{k}'] = 1.0 if found else 0.0
    out[f'{prefix}mrr@10'] = next((1 / r for r, item in enumerate(ranked[:10], 1) if item in gold), 0.0)
    dcg = sum(1 / math.log2(r + 1) for r, item in enumerate(ranked[:10], 1) if item in gold)
    ideal = sum(1 / math.log2(r + 1) for r in range(1, min(len(gold), 10) + 1))
    out[f'{prefix}ndcg@10'] = dcg / ideal if ideal else 0.0
    return out


def retrieval_metrics(row, retrieved_chunks, doc_of):
    """Doc-level untuk semua instance dengan gold_docs; chunk-level hanya bila gold_chunks tersedia."""
    out = {}
    unique_chunks = [c for c in dict.fromkeys(retrieved_chunks or []) if c]
    docs = []
    for chunk in unique_chunks:
        doc = doc_of(chunk)
        if doc and doc not in docs:
            docs.append(doc)
    if row.get('gold_docs'):
        out.update(_rank_metrics(set(row['gold_docs']), docs, 'doc_'))
    if row.get('gold_chunks'):
        out.update(_rank_metrics(set(row['gold_chunks']), unique_chunks, 'chunk_'))
    return out


def gold_verdict(row):
    if row.get('gold_verdict') in VERDICTS:
        return row['gold_verdict']
    return None if row.get('is_answerable') else 'NOT_ENOUGH_EVIDENCE'


def item_metrics(row, result, doc_of):
    """Metrik satu instance dari hasil pipeline (result = keluaran Engine.run)."""
    contract = result['contract']
    predicted = contract['final_verdict']
    flags = set(contract['verification_flags'])
    claims = contract['atomic_claims']
    confident = [c for c in claims if c['verdict'] != 'NOT_ENOUGH_EVIDENCE']
    unsupported = [c for c in confident if not (c['evidence_for'] or c['evidence_against'])]
    out = {
        'predicted': predicted,
        'abstained': predicted == 'NOT_ENOUGH_EVIDENCE',
        'false_confident': (1.0 if predicted != 'NOT_ENOUGH_EVIDENCE' else 0.0) if not row.get('is_answerable') else None,
        'false_refusal': (1.0 if predicted == 'NOT_ENOUGH_EVIDENCE' else 0.0) if row.get('is_answerable') else None,
        'unsupported_claim_rate': (len(unsupported) / len(confident)) if confident else None,
        'contract_parse_failed': 1.0 if 'contract_parse_failed' in flags else 0.0,
        'latency_ms': result['usage']['latency_ms'],
        'total_tokens': result['usage']['total_tokens'],
        'llm_calls': result['usage']['llm_calls'],
        'retries': result['usage']['retries'],
    }
    gold = gold_verdict(row)
    out['gold_verdict'] = gold
    out['verdict_correct'] = (1.0 if predicted == gold else 0.0) if gold else None
    context = result['context_chunk_ids']
    if row.get('gold_docs'):
        context_docs = {doc_of(c) for c in context}
        out['evidence_recall'] = len(context_docs & set(row['gold_docs'])) / len(set(row['gold_docs']))
        cited = {e['doc_id'] for c in claims for e in c['evidence_for'] + c['evidence_against']}
        out['citation_precision'] = (len(cited & set(row['gold_docs'])) / len(cited)) if cited else None
    if result.get('tools'):
        tools = result['tools']
        out['tool_correctness'] = tools['tool_correctness']
        out['unsafe_call_rate'] = (tools['unsafe_calls'] / tools['total_calls']) if tools['total_calls'] else 0.0
        out['budget_overrun'] = 1.0 if tools['budget_exceeded'] else 0.0
    return out


def macro_f1(pairs):
    pairs = [(g, p) for g, p in pairs if g]
    if not pairs:
        return None
    scores = {}
    for label in VERDICTS:
        tp = sum(1 for g, p in pairs if g == label and p == label)
        fp = sum(1 for g, p in pairs if g != label and p == label)
        fn = sum(1 for g, p in pairs if g == label and p != label)
        scores[label] = (2 * tp / (2 * tp + fp + fn)) if (2 * tp + fp + fn) else None
    present = [v for k, v in scores.items() if v is not None and any(g == k for g, _ in pairs)]
    return {'macro_f1': mean(present), 'per_class': scores, 'n': len(pairs)}


def aggregate_items(items):
    """Agregasi satu repeat: items = daftar dict metrik per instance."""
    keys = {k for item in items for k, v in item.items() if isinstance(v, (int, float)) and k != 'latency_ms'}
    summary = {k: mean([item.get(k) for item in items]) for k in keys}
    latencies = [item['latency_ms'] for item in items if item.get('latency_ms') is not None]
    summary['latency_mean_ms'] = mean(latencies)
    summary['latency_p95_ms'] = percentile(latencies, 0.95)
    summary['n'] = len(items)
    f1 = macro_f1([(item.get('gold_verdict'), item.get('predicted')) for item in items if item.get('predicted')])
    if f1:
        summary['macro_f1'] = f1['macro_f1']
        summary['macro_f1_n'] = f1['n']
    return summary


def aggregate_repeats(repeat_summaries):
    keys = {k for s in repeat_summaries for k in s}
    out = {}
    for key in keys:
        values = [s.get(key) for s in repeat_summaries]
        out[key] = {'mean': mean(values), 'std': std(values), 'values': values}
    return out
