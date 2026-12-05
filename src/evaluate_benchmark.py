"""Evaluasi retrieval pada dataset benchmark beranotasi."""
import argparse
import json
import math
import statistics
import sys
import time
from pathlib import Path
from types import SimpleNamespace

from src import rag

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATASET = ROOT / 'tests/benchmark_v2.jsonl'
OUTPUT = ROOT / 'outputs'
METRIC_KEYS = ('precision_at_k', 'recall_at_k', 'mrr_at_k', 'ndcg_at_k', 'hit_at_k')
THRESHOLDS = (0.70, 0.75, 0.80, 0.82, 0.85, 0.88, 0.90)


def load_dataset(path):
    rows = []
    with Path(path).open(encoding='utf-8') as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f'{Path(path).name}:{number}: JSON tidak valid') from exc
    if not rows:
        raise ValueError('Dataset evaluasi kosong.')
    return rows


def mean(values):
    values = [value for value in values if value is not None]
    return sum(values) / len(values) if values else None


def ndcg_at_k(gold, ranked, k):
    dcg = sum(1 / math.log2(rank + 1) for rank, item in enumerate(ranked[:k], 1) if item in gold)
    ideal = sum(1 / math.log2(rank + 1) for rank in range(1, min(len(gold), k) + 1))
    return dcg / ideal if ideal else 0.0


def doc_metrics(gold_docs, hits, k):
    ranked = []
    seen = set()
    for hit in hits[:k]:
        doc_id = hit.get('payload', {}).get('doc_id')
        if doc_id and doc_id not in seen:
            seen.add(doc_id)
            ranked.append(doc_id)
    gold = set(gold_docs)
    found = [doc_id for doc_id in ranked if doc_id in gold]
    return {
        'precision_at_k': len(found) / k if k else 0.0,
        'recall_at_k': len(found) / len(gold) if gold else 0.0,
        'mrr_at_k': next((1 / rank for rank, doc_id in enumerate(ranked, 1)
                          if doc_id in gold), 0.0),
        'ndcg_at_k': ndcg_at_k(gold, ranked, k),
        'hit_at_k': int(bool(found)),
    }


def eval_chunk_metrics(gold_chunks, hits, k):
    gold = set(gold_chunks)
    ranked = list(dict.fromkeys(
        hit['payload']['chunk_id'] for hit in hits[:k] if hit.get('payload', {}).get('chunk_id')
    ))
    base = rag.chunk_metrics(gold, hits, k)
    return {**base, 'ndcg_at_k': ndcg_at_k(gold, ranked, k)}


def summarize(rows, metric_key):
    values = [row[metric_key] for row in rows if row.get(metric_key)]
    if not values:
        return {'n': 0}
    summary = {'n': len(values)}
    for key in METRIC_KEYS:
        summary[key] = mean([value[key] for value in values])
    return summary


def grouped_summary(rows, field, metric_key):
    groups = {}
    for row in rows:
        groups.setdefault(str(row.get(field) or ''), []).append(row)
    return {key: summarize(group, metric_key) for key, group in sorted(groups.items())}


def max_dense_score(hits, mode):
    values = []
    for hit in hits:
        if 'dense_score' in hit:
            values.append(float(hit['dense_score']))
        elif mode == 'dense' and 'score' in hit:
            values.append(float(hit['score']))
    return max(values) if values else None


def score_stats(values):
    values = [value for value in values if value is not None]
    if not values:
        return {'n': 0}
    return {
        'n': len(values),
        'min': min(values),
        'max': max(values),
        'mean': mean(values),
        'median': statistics.median(values),
    }


def abstention_analysis(results, mode):
    if mode == 'keyword':
        return {
            'supported': False,
            'note': 'Mode keyword memakai skor BM25; threshold cosine tidak berlaku.',
        }
    in_corpus = [row for row in results
                 if row['gold_level'] != 'out_of_corpus' and row['max_dense_score'] is not None]
    out_corpus = [row for row in results
                  if row['gold_level'] == 'out_of_corpus' and row['max_dense_score'] is not None]
    curve = []
    for threshold in THRESHOLDS:
        curve.append({
            'threshold': threshold,
            'abstention_rate_out_of_corpus': mean([
                1.0 if row['max_dense_score'] < threshold else 0.0 for row in out_corpus
            ]),
            'false_abstain_rate_answerable': mean([
                1.0 if row['max_dense_score'] < threshold else 0.0 for row in in_corpus
            ]),
        })
    return {
        'supported': True,
        'in_corpus': score_stats([row['max_dense_score'] for row in in_corpus]),
        'out_of_corpus': score_stats([row['max_dense_score'] for row in out_corpus]),
        'curve': curve,
    }


def run_evaluation(settings, model, dataset, mode, k, limit=None):
    args = SimpleNamespace(mode=mode, k=k, topic='', status_hukum='', domain='',
                           instansi='', tahun='', min_score=None)
    rows = dataset[:limit] if limit else dataset
    results = []
    for index, row in enumerate(rows, 1):
        hits, timing = rag.retrieve(settings, model, row['question'], args)
        chunk_metrics = (eval_chunk_metrics(row['gold_chunks'], hits, k)
                         if row.get('gold_chunks') else None)
        results.append({
            'id': row['id'],
            'question': row['question'],
            'topic': row.get('topic'),
            'difficulty': row.get('difficulty'),
            'query_type': row.get('query_type'),
            'agreement': row.get('agreement'),
            'is_answerable': row.get('is_answerable'),
            'gold_level': row.get('gold_level'),
            'gold_quality': row.get('gold_quality'),
            'gold_docs': row.get('gold_docs', []),
            'gold_chunks_count': len(row.get('gold_chunks', [])),
            'metrics_doc': doc_metrics(row.get('gold_docs', []), hits, k),
            'metrics_chunk': chunk_metrics,
            'max_dense_score': max_dense_score(hits, mode),
            'timing': timing,
            'hits': [{
                'chunk_id': hit.get('chunk_id'),
                'doc_id': hit.get('doc_id'),
                'score': hit.get('score'),
                'dense_score': hit.get('dense_score'),
                'keyword_score': hit.get('keyword_score'),
                'retrieval_sources': hit.get('retrieval_sources'),
            } for hit in hits],
        })
        if index % 20 == 0:
            print(f'  {mode} k={k}: {index}/{len(rows)}', flush=True)

    answerable = [row for row in results if row['gold_level'] != 'out_of_corpus']
    summary = {
        'doc_level': summarize(answerable, 'metrics_doc'),
        'chunk_level': summarize(results, 'metrics_chunk'),
        'by_topic': grouped_summary(answerable, 'topic', 'metrics_doc'),
        'by_difficulty': grouped_summary(answerable, 'difficulty', 'metrics_doc'),
        'by_query_type': grouped_summary(answerable, 'query_type', 'metrics_doc'),
        'by_agreement': grouped_summary(answerable, 'agreement', 'metrics_doc'),
        'gold_level': {
            'answerable': len(answerable),
            'out_of_corpus': len(results) - len(answerable),
        },
    }
    return {
        'mode': mode,
        'k': k,
        'summary': summary,
        'abstention': abstention_analysis(results, mode),
        'results': results,
    }


def evaluate(args):
    settings = rag.load(ROOT / 'src/config.json')
    rag.check_index(settings)
    dataset = load_dataset(args.dataset)
    modes = [item.strip() for item in args.modes.split(',') if item.strip()]
    ks = [int(item) for item in args.k.split(',') if item.strip()]
    unknown = [mode for mode in modes if mode not in rag.RETRIEVAL_MODES]
    if unknown:
        raise ValueError(f'Mode retrieval tidak dikenal: {", ".join(unknown)}')

    runs = []
    for mode in modes:
        print(f'Memuat model untuk mode {mode}...', flush=True)
        model = rag.embedder(settings) if mode != 'keyword' else None
        for k in ks:
            print(f'Menjalankan {mode} k={k}...', flush=True)
            runs.append(run_evaluation(settings, model, dataset, mode, k, args.limit))

    path = OUTPUT / time.strftime('eval_benchmark_%Y%m%d_%H%M%S.json')
    rag.save(path, {'dataset': str(args.dataset), 'runs': runs})
    for run in runs:
        doc = run['summary']['doc_level']
        chunk = run['summary']['chunk_level']
        print(json.dumps({
            'mode': run['mode'],
            'k': run['k'],
            'doc_n': doc.get('n', 0),
            'doc_precision_at_k': doc.get('precision_at_k'),
            'doc_recall_at_k': doc.get('recall_at_k'),
            'doc_mrr_at_k': doc.get('mrr_at_k'),
            'doc_hit_at_k': doc.get('hit_at_k'),
            'chunk_n': chunk.get('n', 0),
            'chunk_precision_at_k': chunk.get('precision_at_k'),
            'chunk_recall_at_k': chunk.get('recall_at_k'),
            'chunk_mrr_at_k': chunk.get('mrr_at_k'),
            'chunk_ndcg_at_k': chunk.get('ndcg_at_k'),
            'chunk_hit_at_k': chunk.get('hit_at_k'),
        }, ensure_ascii=False))
    print(f'Tersimpan: {path.relative_to(ROOT)}')
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', type=Path, default=DEFAULT_DATASET)
    parser.add_argument('--modes', default='dense,keyword,hybrid',
                        help='Daftar mode dipisah koma: dense,keyword,hybrid')
    parser.add_argument('--k', default='5,10', help='Daftar nilai k dipisah koma')
    parser.add_argument('--limit', type=int, help='Batasi jumlah query untuk smoke test')
    args = parser.parse_args(argv)
    if args.limit is not None and args.limit < 1:
        parser.error('--limit minimal 1')
    try:
        return evaluate(args)
    except (OSError, ValueError, ImportError, RuntimeError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
