"""Metrik retrieval dan verdict (ProjectPlan v0.2 Bagian 11)."""
import math
import re
import statistics

VERDICTS = ('SUPPORTED', 'REFUTED', 'NOT_ENOUGH_EVIDENCE')
_STOPWORDS = set(
    'yang dan atau untuk dengan dari pada dalam adalah akan oleh para serta sebagai ini itu '
    'tidak dapat harus wajib setiap bagi suatu tersebut telah sudah apakah berapa bagaimana '
    'apa saja per usaha klaim didukung dokumen ketentuan regulasi pasal ayat nomor tahun'.split()
)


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


def _expand_base_chunks(chunk_ids, base_chunks_of=None):
    ordered = []
    seen = set()
    for cid in chunk_ids or []:
        if not cid:
            continue
        mapped = base_chunks_of(cid) if base_chunks_of else [cid]
        for base_id in mapped or [cid]:
            if base_id and base_id not in seen:
                seen.add(base_id)
                ordered.append(base_id)
    return ordered


def retrieval_metrics(row, retrieved_chunks, doc_of, base_chunks_of=None):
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
        ranked_base = _expand_base_chunks(unique_chunks, base_chunks_of)
        out.update(_rank_metrics(set(row['gold_chunks']), ranked_base, 'chunk_'))
    return out


def has_evidence(row):
    if 'has_corpus_evidence' in row:
        return bool(row['has_corpus_evidence'])
    return bool(row.get('is_answerable')) and row.get('gold_level') != 'out_of_corpus'


def gold_verdict(row):
    if row.get('gold_verdict') in VERDICTS:
        return row['gold_verdict']
    if not has_evidence(row):
        return 'NOT_ENOUGH_EVIDENCE'
    question = str(row.get('question') or row.get('query') or '').strip().lower()
    if row.get('query_type') == 'negative_constraint' and question.startswith('apakah '):
        return 'REFUTED'
    return 'SUPPORTED'


def _content_terms(text):
    return {
        w for w in re.findall(r'[a-z0-9]+', (text or '').lower())
        if len(w) > 3 and w not in _STOPWORDS and not w.isdigit()
    }


def _numbers(text):
    return {
        re.sub(r'[.,]', '', n)
        for n in re.findall(r'\b\d+(?:[.,]\d+)*\b', text or '')
        if len(re.sub(r'[.,]', '', n)) >= 1
    }


def is_claim_supported_by_context(claim_item, context_by_label):
    """Audit apakah klaim ber-verdict yakin benar-benar didukung oleh passage konteks yang disitasi."""
    cited_refs = (claim_item.get('evidence_for') or []) + (claim_item.get('evidence_against') or [])
    if not cited_refs or not context_by_label:
        return False
    cited_passages = [
        context_by_label[ref['label']]
        for ref in cited_refs
        if isinstance(ref, dict) and ref.get('label') in context_by_label
    ]
    if not cited_passages:
        return False
    passage_blob = ' '.join(
        f"{p.get('document_title') or ''} {p.get('heading_path') or ''} {p.get('content') or p.get('excerpt') or ''}"
        for p in cited_passages
    ).lower()
    claim_blob = f"{claim_item.get('text') or ''} {claim_item.get('rationale') or ''}"
    terms = _content_terms(claim_blob)
    if terms:
        overlap = sum(1 for w in terms if w in passage_blob) / len(terms)
        if overlap < 0.42:
            return False
    claim_nums = _numbers(claim_item.get('text') or '')
    if claim_nums:
        passage_nums = _numbers(passage_blob)
        if not (claim_nums & passage_nums):
            return False
    return True


def item_metrics(row, result, doc_of, base_chunks_of=None):
    """Metrik satu instance dari hasil pipeline (result = keluaran Engine.run)."""
    contract = result['contract']
    flags = set(contract['verification_flags'])
    is_retrieval_only = 'retrieval_only' in flags
    predicted = None if is_retrieval_only else contract['final_verdict']
    claims = contract['atomic_claims']
    context_items = result.get('context') or []
    context_by_label = {item['label']: item for item in context_items if isinstance(item, dict) and item.get('label')}

    confident = [c for c in claims if c['verdict'] != 'NOT_ENOUGH_EVIDENCE']
    uncited_flags = 1 if 'verdict_without_valid_citation' in flags else 0
    unsupported = [c for c in confident if not is_claim_supported_by_context(c, context_by_label)]
    total_confident_attempts = len(confident) + uncited_flags
    unsupported_count = len(unsupported) + uncited_flags
    unsupported_rate = (
        None if is_retrieval_only
        else (unsupported_count / total_confident_attempts) if total_confident_attempts else 0.0
    )
    groundedness = (
        None if (is_retrieval_only or unsupported_rate is None)
        else (1.0 - unsupported_rate) if total_confident_attempts else None
    )

    has_ev = has_evidence(row)
    usage = result['usage']
    out = {
        'predicted': predicted,
        'abstained': (predicted == 'NOT_ENOUGH_EVIDENCE') if predicted is not None else None,
        'false_confident': (
            None if is_retrieval_only else ((1.0 if predicted != 'NOT_ENOUGH_EVIDENCE' else 0.0) if not has_ev else None)
        ),
        'false_refusal': (
            None if is_retrieval_only else ((1.0 if predicted == 'NOT_ENOUGH_EVIDENCE' else 0.0) if has_ev else None)
        ),
        'unsupported_claim_rate': unsupported_rate,
        'groundedness': groundedness,
        'contract_parse_failed': None if is_retrieval_only else (1.0 if 'contract_parse_failed' in flags else 0.0),
        'latency_ms': usage['latency_ms'],
        'total_tokens': usage['total_tokens'],
        'context_tokens_used': usage.get('context_tokens_used'),
        'index_chunks': usage.get('index_chunks'),
        'index_size_mb': usage.get('index_size_mb'),
        'llm_calls': usage['llm_calls'],
        'retries': usage['retries'],
    }
    gold = gold_verdict(row)
    out['gold_verdict'] = gold
    out['verdict_correct'] = (1.0 if predicted == gold else 0.0) if (gold and predicted is not None) else None
    context = result['context_chunk_ids']
    if row.get('gold_docs'):
        context_docs = {doc_of(c) for c in context if c}
        out['evidence_recall'] = len(context_docs & set(row['gold_docs'])) / len(set(row['gold_docs']))
        cited = {e['doc_id'] for c in claims for e in c['evidence_for'] + c['evidence_against']}
        out['citation_precision'] = (len(cited & set(row['gold_docs'])) / len(cited)) if cited else None
    if row.get('gold_chunks'):
        context_base = set(_expand_base_chunks(context, base_chunks_of))
        out['passage_recall'] = len(context_base & set(row['gold_chunks'])) / len(set(row['gold_chunks']))
    if result.get('tools'):
        tools = result['tools']
        out['tool_correctness'] = tools['tool_correctness']
        out['unsafe_call_rate'] = (tools['unsafe_calls'] / tools['total_calls']) if tools['total_calls'] else 0.0
        out['budget_overrun'] = 1.0 if (tools.get('budget_exceeded') or tools.get('over_budget_requested')) else 0.0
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
        if f1['macro_f1'] and f1['macro_f1'] > 0 and summary.get('total_tokens') is not None:
            summary['cost_tokens_per_f1'] = summary['total_tokens'] / f1['macro_f1']
    return summary


def aggregate_repeats(repeat_summaries):
    keys = {k for s in repeat_summaries for k in s}
    out = {}
    for key in keys:
        values = [s.get(key) for s in repeat_summaries]
        out[key] = {'mean': mean(values), 'std': std(values), 'values': values}
    return out
