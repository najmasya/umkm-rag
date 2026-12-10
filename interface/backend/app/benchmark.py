"""Benchmark, stratified split deterministik train/dev/test (15:15:70), dan lock test (ProjectPlan Bagian 6.2)."""
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone

from . import settings

LOCK_PATH = settings.DATA_DIR / 'split_lock.json'
ACCESS_LOG = settings.LOGS_DIR / 'test_access.jsonl'
SPLITS = ('train', 'dev', 'test')


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def has_corpus_evidence(row):
    return bool(row.get('is_answerable')) and row.get('gold_level') != 'out_of_corpus'


def infer_gold_verdict(row):
    explicit = str(row.get('gold_verdict') or '').strip().upper()
    if explicit in ('SUPPORTED', 'REFUTED', 'NOT_ENOUGH_EVIDENCE'):
        return explicit
    if not has_corpus_evidence(row):
        return 'NOT_ENOUGH_EVIDENCE'
    question = str(row.get('question') or row.get('query') or '').strip().lower()
    if row.get('query_type') == 'negative_constraint' and question.startswith('apakah '):
        return 'REFUTED'
    return 'SUPPORTED'


def slice_of(row):
    if not has_corpus_evidence(row):
        return 'no-evidence'
    qtype = row.get('query_type') or 'factoid'
    if qtype == 'factoid' and row.get('difficulty') == 'easy':
        return 'easy'
    return qtype


def _hash_key(prefix, row_id):
    return hashlib.sha256(f'{settings.SPLIT_SEED}:{prefix}:{row_id}'.encode()).hexdigest()


def _stratum(row):
    if not row.get('is_answerable'):
        return '0_unanswerable'
    if row.get('gold_level') == 'out_of_corpus':
        return '1_out_of_corpus'
    return f"2_topic_{row.get('topic') or 'other'}"


def _largest_remainder(capacities, quotas, target_total):
    floors = {k: min(capacities[k], int(quotas[k])) for k in capacities}
    rem = target_total - sum(floors.values())
    order = sorted(
        capacities.keys(),
        key=lambda k: (-(quotas[k] - floors[k]) if floors[k] < capacities[k] else 1.0, k),
    )
    for k in order:
        if rem <= 0:
            break
        if floors[k] < capacities[k]:
            floors[k] += 1
            rem -= 1
    return floors


def load_rows():
    rows = []
    with open(settings.BENCHMARK_PATH, encoding='utf-8') as stream:
        for line in stream:
            if line.strip():
                rows.append(json.loads(line))

    total = len(rows)
    target_train = round(total * settings.TRAIN_RATIO)
    target_dev = round(total * settings.DEV_RATIO)

    strata = defaultdict(list)
    for row in rows:
        strata[_stratum(row)].append(row)

    for key in strata:
        # Urutkan deterministik per (query_type, gold_level, hash) agar variasi kesulitan tersebar rata
        strata[key].sort(
            key=lambda r: (
                0 if r.get('query_type') != 'factoid' else 1,
                0 if r.get('gold_level') == 'chunk' else 1,
                _hash_key('stratum', r['id']),
            )
        )

    caps_all = {k: len(v) for k, v in strata.items()}
    quotas_train = {k: len(v) * settings.TRAIN_RATIO for k, v in strata.items()}
    alloc_train = _largest_remainder(caps_all, quotas_train, target_train)

    caps_rem = {k: caps_all[k] - alloc_train[k] for k in strata}
    quotas_dev = {k: len(v) * settings.DEV_RATIO for k, v in strata.items()}
    alloc_dev = _largest_remainder(caps_rem, quotas_dev, target_dev)

    split_map = {}
    parity = 0
    for k in sorted(strata.keys()):
        group = list(strata[k])
        # Urutkan murni berdasarkan hash seed per stratum agar proporsi slice (factoid/multi-hop/negative_constraint) alami & merata
        group.sort(key=lambda r: _hash_key('pick', r['id']))
        nt = alloc_train[k]
        nd = alloc_dev[k]
        t_assigned, d_assigned = 0, 0
        for item in group[: nt + nd]:
            rid = item['id']
            if ((parity % 2 == 0) and t_assigned < nt) or d_assigned >= nd:
                split_map[rid] = 'train'
                t_assigned += 1
            else:
                split_map[rid] = 'dev'
                d_assigned += 1
            parity += 1
        for item in group[nt + nd :]:
            split_map[item['id']] = 'test'

    for row in rows:
        row['split'] = split_map[row['id']]
        row['has_corpus_evidence'] = has_corpus_evidence(row)
        row['gold_verdict'] = infer_gold_verdict(row)
        row['slice'] = slice_of(row)
        row['_rank'] = _hash_key('order', row['id'])
    rows.sort(key=lambda r: r['_rank'])
    return rows


def manifest(rows):
    out = {}
    for name in SPLITS:
        ids = sorted(r['id'] for r in rows if r['split'] == name)
        out[name] = {'n': len(ids), 'sha256': hashlib.sha256('\n'.join(ids).encode()).hexdigest()}
    return out


def lock_state(rows=None):
    rows = rows or load_rows()
    current = {'benchmark_sha256': file_sha256(settings.BENCHMARK_PATH), **manifest(rows)}
    if not LOCK_PATH.is_file():
        return {'locked': False, 'current': current}
    lock = json.loads(LOCK_PATH.read_text(encoding='utf-8'))
    intact = (
        lock.get('test', {}).get('sha256') == current['test']['sha256']
        and lock.get('benchmark_sha256') == current['benchmark_sha256']
    )
    return {'locked': True, 'intact': intact, 'lock': lock, 'current': current}


def lock_test():
    rows = load_rows()
    state = lock_state(rows)
    if state['locked']:
        raise ValueError('Split test sudah di-lock; perubahan setelah lock dilarang.')
    lock = {
        **state['current'],
        'locked_at': datetime.now(timezone.utc).isoformat(),
        'seed': settings.SPLIT_SEED,
        'ratios': {'train': settings.TRAIN_RATIO, 'dev': settings.DEV_RATIO, 'test': settings.TEST_RATIO},
    }
    LOCK_PATH.write_text(json.dumps(lock, indent=2), encoding='utf-8')
    return lock_state(rows)


def select(split, limit=None, slices=None):
    rows = [r for r in load_rows() if split == 'all' or r['split'] == split]
    if slices:
        rows = [r for r in rows if r['slice'] in slices]
    return rows[:limit] if limit else rows


def log_test_access(run_id, ref):
    with open(ACCESS_LOG, 'a', encoding='utf-8') as stream:
        stream.write(json.dumps({'at': datetime.now(timezone.utc).isoformat(), 'run_id': run_id, 'ref': ref}) + '\n')


def public_row(row):
    return {
        key: row.get(key)
        for key in (
            'id', 'question', 'topic', 'difficulty', 'query_type', 'slice', 'split',
            'is_answerable', 'has_corpus_evidence', 'gold_verdict', 'expected_answer',
            'relevant_final', 'gold_docs', 'gold_chunks', 'gold_level', 'gold_quality',
        )
    }


def stats(rows):
    def count(key, subset=None):
        out = {}
        for row in (subset if subset is not None else rows):
            out[row[key]] = out.get(row[key], 0) + 1
        return out

    by_split_detail = {}
    for s in SPLITS:
        sub = [r for r in rows if r['split'] == s]
        by_split_detail[s] = {
            'total': len(sub),
            'answerable': sum(1 for r in sub if r['has_corpus_evidence']),
            'unanswerable': sum(1 for r in sub if not r['has_corpus_evidence']),
            'raw_unanswerable': sum(1 for r in sub if not r['is_answerable']),
            'out_of_corpus': sum(1 for r in sub if r['gold_level'] == 'out_of_corpus'),
            'by_verdict': count('gold_verdict', sub),
            'by_slice': count('slice', sub),
            'by_topic': count('topic', sub),
        }

    return {
        'total': len(rows),
        'by_split': count('split'),
        'by_split_detail': by_split_detail,
        'by_verdict': count('gold_verdict'),
        'by_slice': count('slice'),
        'by_difficulty': count('difficulty'),
        'by_topic': count('topic'),
        'answerable': sum(1 for r in rows if r['has_corpus_evidence']),
        'raw_answerable': sum(1 for r in rows if r['is_answerable']),
        'with_gold_chunks': sum(1 for r in rows if r['gold_chunks']),
    }
