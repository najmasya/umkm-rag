"""Smoke test pipeline + runner dalam mode demo (tanpa server HTTP).

Jalankan dari interface/backend:  ..\..\.venv\Scripts\python.exe smoke_test.py
"""
import time

from app import catalog, runner
from app.pipelines import ENGINE

claim = 'Wajib Pajak orang pribadi UMKM tidak dikenai PPh final sampai peredaran bruto Rp500 juta'
print('live_ready', ENGINE.health()['live_ready'])
for b in ['B0', 'B1', 'B2', 'B3', 'B4', 'B6']:
    r = ENGINE.run(catalog.build_spec(b), claim, run_mode='demo', config_id=b)
    print(b, r['contract']['final_verdict'], r['contract']['verification_flags'], r['usage']['latency_ms'], 'ms',
          'ctx', len(r['context']), 'fb', r['fallbacks'][:1])
r = ENGINE.run(catalog.build_spec('B6'), 'ajukan izin PIRT saya sekarang', run_mode='demo')
print('guard', r['contract']['verification_flags'], r['tools']['calls'][0]['error'])
r = ENGINE.run(catalog.build_spec('B2'), 'x', as_of='1800-01-01', run_mode='demo')
print('bad as_of', r['contract']['verification_flags'])
r = ENGINE.run(catalog.build_spec('B6'), 'Apakah label produk wajib mencantumkan tanggal kedaluwarsa halal?', run_mode='demo')
print('B6 tools', [(c['tool'], c['ok']) for c in r['tools']['calls']], r['contract']['verification_flags'])

m = runner.start({'kind': 'config', 'ref': 'B3', 'split': 'dev', 'limit': 6, 'repeats': 3, 'stage': 'retrieval', 'run_mode': 'demo'})
rid = m['run_id']
for _ in range(180):
    s = runner.get_run(rid)
    if s['state']['status'] in ('completed', 'failed', 'cancelled'):
        break
    time.sleep(1)
print(s['state'])
if 'summary' in s:
    o = s['summary']['overall']
    print({k: round(v['mean'], 3) for k, v in o.items() if k in ('doc_recall@5', 'doc_mrr@10', 'doc_ndcg@10', 'latency_mean_ms', 'n') and v['mean'] is not None})
try:
    runner.start({'kind': 'config', 'ref': 'B3', 'split': 'test', 'limit': 2, 'run_mode': 'demo'})
except ValueError as exc:
    print('test before lock ->', exc)
