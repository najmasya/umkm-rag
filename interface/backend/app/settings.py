"""Pengaturan backend dan path. Backend memakai paket `src` dari proyek umkm-rag."""
import os
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
INTERFACE_DIR = BACKEND_DIR.parent
PROJECT_ROOT = INTERFACE_DIR.parent          # umkm-rag/
DATA_DIR = BACKEND_DIR / 'data'
RUNS_DIR = DATA_DIR / 'runs'
LOGS_DIR = DATA_DIR / 'logs'
PROMPT_DIR = BACKEND_DIR / 'prompts'
BENCHMARK_PATH = PROJECT_ROOT / 'tests' / 'benchmark_v2.jsonl'

for directory in (DATA_DIR, RUNS_DIR, LOGS_DIR):
    directory.mkdir(parents=True, exist_ok=True)

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / '.env')
except ImportError:
    pass

# Model LoRA/QLoRA (B5) hanya aktif jika nama model Ollama berisi adapter disediakan.
LORA_MODEL = os.environ.get('UMKM_LORA_MODEL', '').strip()
VERIFIER_MODEL = os.environ.get('UMKM_VERIFIER_MODEL', '').strip()   # kosong = generator yang sama, prompt berbeda
SPLIT_SEED = int(os.environ.get('UMKM_SPLIT_SEED', '20261125'))
TRAIN_RATIO = 0.15
DEV_RATIO = 0.15
TEST_RATIO = 0.70
CORPUS_SNAPSHOT_DATE = os.environ.get('UMKM_SNAPSHOT_DATE', '2026-12-01')
TEMPERATURE = float(os.environ.get('UMKM_TEMPERATURE', '0.2'))
TOP_P = float(os.environ.get('UMKM_TOP_P', '0.9'))
