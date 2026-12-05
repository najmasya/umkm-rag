"""Benchmark, split deterministik dev/test, dan lock test (ProjectPlan v0.2 Bagian 6.2)."""
import hashlib
import json
from datetime import datetime, timezone

from . import settings

LOCK_PATH = settings.DATA_DIR / 'split_lock.json'
ACCESS_LOG = settings.LOGS_DIR / 'test_access.jsonl'


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def slice_of(row):
    return 'no-evidence' if not row.get('is_answerable') else (row.get('query_type') or 'factoid')


def load_rows():
    rows = []
    with open(settings.BENCHMARK_PATH, encoding='utf-8') as stream:
        for line in stream:
            if line.strip():
                rows.append(json.loads(line))
    order = sorted(rows, key=lambda r: hashlib.sha256(f"{settings.SPLIT_SEED}:{r['id']}".encode()).hexdigest())
    n_train = round(len(order) * settings.TRAIN_RATIO)
    n_dev = round(len(order) * settings.DEV_RATIO)
    split = {
        r['id']: ('train' if index < n_train else ('dev' if index < n_train + n_dev else 'test'))
        for index, r in enumerate(order)
    }
    rank = {r['id']: index for index, r in enumerate(order)}
    for row in rows:
        row['split'] = split[row['id']]
        row['slice'] = slice_of(row)
        row['_rank'] = rank[row['id']]
    rows.sort(key=lambda r: r['_rank'])
    return rows


def manifest(rows):
    out = {}
    for name in ('train', 'dev', 'test'):
        ids = sorted(r['id'] for r in rows if r['split'] == name)
        out[name] = {'n': len(ids), 'sha256': hashlib.sha256('\n'.join(ids).encode()).hexdigest()}
    return out


def lock_state(rows=None):
    rows = rows or load_rows()
    current = {'benchmark_sha256': file_sha256(settings.BENCHMARK_PATH), **manifest(rows)}
    if not LOCK_PATH.is_file():
        return {'locked': False, 'current': current}
    lock = json.loads(LOCK_PATH.read_text(encoding='utf-8'))
    intact = lock['test']['sha256'] == current['test']['sha256'] and lock['benchmark_sha256'] == current['benchmark_sha256']
    return {'locked': True, 'intact': intact, 'lock': lock, 'current': current}


def lock_test():
    rows = load_rows()
    state = lock_state(rows)
    if state['locked']:
        raise ValueError('Split test sudah di-lock; perubahan setelah lock dilarang.')
    lock = {**state['current'], 'locked_at': datetime.now(timezone.utc).isoformat(), 'seed': settings.SPLIT_SEED,
            'train_ratio': settings.TRAIN_RATIO, 'dev_ratio': settings.DEV_RATIO}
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
    return {key: row.get(key) for key in ('id', 'question', 'topic', 'difficulty', 'query_type', 'slice', 'split',
                                           'is_answerable', 'expected_answer', 'relevant_clause', 'gold_docs',
                                           'gold_chunks', 'gold_level', 'gold_quality', 'agreement')}


def stats(rows):
    def count(key):
        out = {}
        for row in rows:
            out[row[key]] = out.get(row[key], 0) + 1
        return out
    return {'total': len(rows), 'by_split': count('split'), 'by_slice': count('slice'), 'by_difficulty': count('difficulty'),
            'by_topic': count('topic'), 'answerable': sum(1 for r in rows if r['is_answerable']),
            'with_gold_chunks': sum(1 for r in rows if r['gold_chunks'])}
