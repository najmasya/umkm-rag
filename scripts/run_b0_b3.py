"""Jalankan eksperimen B0-B3 secara berurutan menggunakan runner resmi backend."""
import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT / 'interface' / 'backend'
for path in (ROOT, BACKEND_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from app import runner  # noqa: E402
from app.pipelines import ENGINE  # noqa: E402


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--configs', nargs='+', default=['B0', 'B1', 'B2', 'B3'],
                        choices=['B0', 'B1', 'B2', 'B3'],
                        help='Daftar konfigurasi yang dijalankan (default: B0 B1 B2 B3)')
    parser.add_argument('--split', choices=['train', 'dev', 'test'], default='dev',
                        help='Split benchmark (default: dev)')
    parser.add_argument('--limit', type=int, default=None,
                        help='Batasi jumlah soal (opsional, mis. 5 atau 10 untuk uji cepat)')
    parser.add_argument('--repeats', type=int, default=3,
                        help='Jumlah pengulangan per konfigurasi (1-5, default: 3)')
    parser.add_argument('--stage', choices=['retrieval', 'full'], default='full',
                        help='Tahap evaluasi: retrieval atau full (default: full)')
    parser.add_argument('--mode', choices=['auto', 'live', 'demo'], default='live',
                        help='Mode eksekusi: live (Qdrant+Ollama), demo, atau auto (default: live)')
    parser.add_argument('--seed', type=int, default=42, help='Seed awal (default: 42)')
    parser.add_argument('--note', default='batch script B0-B3', help='Catatan pada manifest run')
    return parser.parse_args()


def _fmt_metric(agg, key, pct=False):
    val = (agg or {}).get(key)
    if not isinstance(val, dict) or val.get('mean') is None:
        return '-'
    mean, std = val['mean'], val.get('std', 0.0)
    if pct:
        return f'{mean * 100:.1f}±{std * 100:.1f}%'
    return f'{mean:.3f}±{std:.3f}'


def main():
    args = parse_args()
    if args.mode == 'live':
        health = ENGINE.health(force=True)
        gen_ok = health['ollama'].get('generator_present', False)
        idx_ok = health['index'].get('ok', False)
        print(f"Health check -> Qdrant: {health['qdrant']['ok']} | Ollama: {health['ollama']['ok']} | "
              f"Generator ({health['generator']}): {gen_ok} | Index: {idx_ok}")
        if not health['live_ready']:
            if not idx_ok:
                print('ERROR: Manifest index belum ditemukan (`outputs/umkm_chunks_multilingual-e5-small_manifest.json`). '
                      'Jalankan `.\\.venv\\Scripts\\python.exe -m src.rag build --rebuild` (atau restore snapshot sesuai PANDUAN_RESTORE.md).',
                      file=sys.stderr)
            else:
                print('ERROR: Mode live belum siap. Pastikan Qdrant & Ollama menyala dan model generator sudah di-pull.',
                      file=sys.stderr)
            return 1

    results = []
    for config_id in args.configs:
        print(f"\n=== Menjalankan {config_id} (split={args.split}, limit={args.limit or 'all'}, "
              f"repeats={args.repeats}, stage={args.stage}, mode={args.mode}) ===", flush=True)
        manifest = runner.start({
            'kind': 'config',
            'ref': config_id,
            'split': args.split,
            'limit': args.limit,
            'repeats': args.repeats,
            'stage': args.stage,
            'run_mode': args.mode,
            'seed': args.seed,
            'note': args.note,
        })
        run_id = manifest['run_id']
        last_done = -1
        while True:
            state = runner.get_state(run_id)
            if state['done'] != last_done:
                last_done = state['done']
                print(f"  [{config_id} | {run_id}] {state['status']} ({state['done']}/{state['total']})", flush=True)
            if state['status'] not in ('queued', 'running'):
                break
            time.sleep(1.5)

        if state['status'] != 'completed':
            print(f"ERROR pada {config_id} ({run_id}): {state.get('error') or state['status']}", file=sys.stderr)
            return 1

        run_data = runner.get_run(run_id)
        summary = run_data.get('summary', {})
        if summary.get('errors'):
            print(f"  PERINGATAN: {summary['errors']} item mengalami error pada {config_id} ({run_id}).", file=sys.stderr)
        results.append((config_id, run_id, summary.get('overall', {})))

    print('\n=== RINGKASAN HASIL B0-B3 ===')
    header = f"{'Config':<6} {'Run ID':<22} {'Macro-F1':<14} {'Doc R@10':<14} {'Chunk nDCG@10':<15} {'FalseConf':<12} {'p95 (ms)':<12}"
    print(header)
    print('-' * len(header))
    for config_id, run_id, agg in results:
        print(
            f"{config_id:<6} {run_id:<22} "
            f"{_fmt_metric(agg, 'macro_f1', pct=True):<14} "
            f"{_fmt_metric(agg, 'doc_recall@10', pct=True):<14} "
            f"{_fmt_metric(agg, 'chunk_ndcg@10'):<15} "
            f"{_fmt_metric(agg, 'false_confident', pct=True):<12} "
            f"{_fmt_metric(agg, 'latency_p95_ms'):<12}"
        )
    print('\nSemua run tersimpan di interface/backend/runs/ dan dapat dilihat di UI menu "Runs & Hasil".')
    return 0


if __name__ == '__main__':
    sys.exit(main())
