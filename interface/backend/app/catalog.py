"""Katalog konfigurasi B0-B6 dan ablation A1-A7 (ProjectPlan v0.2, Bagian 9 dan 10).

Setiap konfigurasi adalah *spec* deklaratif; pipeline membaca spec yang sama sehingga
ablation = satu override variabel terhadap konfigurasi dasar.
"""
from copy import deepcopy

DEFAULT_SPEC = {
    'retrieval': 'none',        # none | dense | keyword | hybrid
    'k': 5,
    'context_tokens': 3000,     # budget konteks (A7)
    'prompt': 'structured',     # zero | structured
    'chunking': 'heading_aware',  # fixed | heading_aware | hierarchical (A1)
    'rerank': False,            # fusi dokumen + passage reranker + metadata filter (B3)
    'adaptive': False,          # planner + sufficiency + retry (B4)
    'max_retries': 2,
    'verifier': False,          # verifier independen + bounded repair (A3)
    'adapter': False,           # LoRA/QLoRA (B5)
    'tools': False,             # guarded tool calling (B6, A5)
    'tool_budget': 6,
}

CONFIGS = [
    {
        'id': 'B0', 'name': 'Direct LLM', 'tier': 'baseline',
        'summary': 'Zero-shot tanpa retrieval, tanpa tool, tanpa verifikasi bukti.',
        'differs': 'Model dasar, sampling, dan kontrak output tetap.',
        'measures': 'Garis dasar pengetahuan parametrik model.',
        'parent': None,
        'spec': {'retrieval': 'none', 'prompt': 'zero'},
    },
    {
        'id': 'B1', 'name': 'Structured Prompted LLM', 'tier': 'prompt',
        'summary': 'Few-shot (hanya train/dev), constraint, schema, dan kebijakan abstain.',
        'differs': 'Prompt terstruktur menggantikan zero-shot.',
        'measures': 'Efek prompt terhadap B0.',
        'parent': 'B0',
        'spec': {'retrieval': 'none', 'prompt': 'structured'},
    },
    {
        'id': 'B2', 'name': 'Naive RAG', 'tier': 'retrieval',
        'summary': 'Dense retrieval + fixed chunk + top-k context.',
        'differs': 'Menambahkan dense retrieval dengan fixed chunking terhadap B1.',
        'measures': 'Efek retrieval dibanding B1.',
        'parent': 'B1',
        'spec': {'retrieval': 'dense', 'chunking': 'fixed', 'prompt': 'structured'},
    },
    {
        'id': 'B3', 'name': 'Hybrid RAG', 'tier': 'retrieval',
        'summary': 'BM25 + dense + fusi + rerank dokumen + metadata filter.',
        'differs': 'Hybrid retrieval menggantikan dense murni.',
        'measures': 'Efektivitas retrieval dan tambahan latensi.',
        'parent': 'B2',
        'spec': {'retrieval': 'hybrid', 'rerank': True, 'prompt': 'structured'},
    },
    {
        'id': 'B4', 'name': 'Self-corrective / Adaptive RAG', 'tier': 'agentic-lite',
        'summary': 'Query planner, evidence sufficiency, retry terbatas, claim verifier, abstain.',
        'differs': 'Menambahkan loop koreksi pada B3.',
        'measures': 'Manfaat retry, kegagalan, dan biaya.',
        'parent': 'B3',
        'spec': {'retrieval': 'hybrid', 'rerank': True, 'adaptive': True, 'verifier': True},
    },
    {
        'id': 'B5', 'name': 'B4 + PEFT (LoRA/QLoRA)', 'tier': 'adaptation',
        'summary': 'Base generator yang sama dipasangi adapter LoRA/QLoRA; retrieval/index/prompt sama.',
        'differs': 'Hanya adapter yang berubah terhadap B4.',
        'measures': 'Gain, overfit, resource, performa OOD.',
        'parent': 'B4',
        'spec': {'retrieval': 'hybrid', 'rerank': True, 'adaptive': True, 'verifier': True, 'adapter': True},
    },
    {
        'id': 'B6', 'name': 'Guarded Agentic LLM', 'tier': 'agentic',
        'summary': 'Structured tool args, otorisasi, temporal checking, verified final answer.',
        'differs': 'Menambahkan tool calling terjaga pada parent (B4 atau B5, dipilih dari dev).',
        'measures': 'Delta agentic terhadap parent identik.',
        'parent': 'B4',
        'spec': {'retrieval': 'hybrid', 'rerank': True, 'adaptive': True, 'verifier': True, 'tools': True},
    },
]

# Hipotesis awal (sebelum dijalankan). Pengguna dapat menyunting sampai ablation pertama dijalankan.
ABLATIONS = [
    {
        'id': 'A1', 'name': 'Strategi chunking', 'base': 'B3',
        'variable': 'chunking', 'measures': 'Passage recall, ukuran index, panjang konteks, groundedness',
        'default_hypothesis': 'Heading-aware dan hierarchical chunking akan menaikkan passage recall dan groundedness dibanding fixed karena pasal/ayat tidak terpotong; biaya: index lebih besar (hierarchical) dan konteks lebih panjang.',
        'variants': [
            {'id': 'A1-fixed', 'label': 'Fixed', 'overrides': {'chunking': 'fixed'}},
            {'id': 'A1-heading', 'label': 'Heading-aware', 'overrides': {'chunking': 'heading_aware'}},
            {'id': 'A1-hier', 'label': 'Hierarchical', 'overrides': {'chunking': 'hierarchical'}},
        ],
    },
    {
        'id': 'A2', 'name': 'Strategi retrieval', 'base': 'B3',
        'variable': 'retrieval', 'measures': 'Recall@5/10, nDCG@10, MRR@10 pada qrels identik',
        'default_hypothesis': 'Hybrid > dense dan BM25 pada istilah teknis (NIB, KBLI, SPP-IRT) karena sinyal leksikal dan semantik saling melengkapi; reranking menambah nDCG@10 dengan kenaikan latensi.',
        'variants': [
            {'id': 'A2-dense', 'label': 'Dense', 'overrides': {'retrieval': 'dense', 'rerank': False, 'adaptive': False, 'verifier': False}},
            {'id': 'A2-bm25', 'label': 'BM25', 'overrides': {'retrieval': 'keyword', 'rerank': False, 'adaptive': False, 'verifier': False}},
            {'id': 'A2-hybrid', 'label': 'Hybrid', 'overrides': {'retrieval': 'hybrid', 'rerank': False, 'adaptive': False, 'verifier': False}},
            {'id': 'A2-hybrid-rerank', 'label': 'Hybrid + rerank', 'overrides': {'retrieval': 'hybrid', 'rerank': True, 'adaptive': False, 'verifier': False}},
        ],
    },
    {
        'id': 'A3', 'name': 'Verifier independen', 'base': 'B4',
        'variable': 'verifier', 'measures': 'Unsupported claims dan false-refusal',
        'default_hypothesis': 'Verifier + bounded repair menurunkan unsupported claims rate, dengan risiko kenaikan false-refusal karena klaim yang meragukan diturunkan menjadi NOT_ENOUGH_EVIDENCE.',
        'variants': [
            {'id': 'A3-off', 'label': 'Tanpa verifier', 'overrides': {'verifier': False}},
            {'id': 'A3-on', 'label': 'Dengan verifier', 'overrides': {'verifier': True}},
        ],
    },
    {
        'id': 'A4', 'name': 'Adapter LoRA/QLoRA', 'base': 'B4',
        'variable': 'adapter', 'measures': 'Gain, overfit, resource, performa OOD',
        'default_hypothesis': 'Adapter menaikkan kepatuhan pada kontrak output dan Macro-F1 verdict, tetapi dapat meregresi kasus no-evidence dan menurunkan performa OOD bila data train sempit.',
        'variants': [
            {'id': 'A4-off', 'label': 'Tanpa adapter', 'overrides': {'adapter': False}},
            {'id': 'A4-on', 'label': 'Dengan adapter', 'overrides': {'adapter': True}},
        ],
    },
    {
        'id': 'A5', 'name': 'Tool calling B6', 'base': 'B6',
        'variable': 'tools', 'measures': 'Tool correctness, unsafe call rate, budget overrun, end-task outcome',
        'default_hypothesis': 'Tool temporal-check meningkatkan temporal accuracy pada slice temporal/conflict; unsafe call rate tetap 0 berkat lapisan otorisasi, dengan biaya latensi tambahan.',
        'variants': [
            {'id': 'A5-off', 'label': 'Tanpa tool', 'overrides': {'tools': False}},
            {'id': 'A5-on', 'label': 'Dengan tool', 'overrides': {'tools': True}},
        ],
    },
    {
        'id': 'A6', 'name': 'Kebijakan retrieval', 'base': 'B4',
        'variable': 'adaptive', 'measures': 'Kualitas per slice (easy / multi-hop / conflict / no-evidence); biaya per kualitas',
        'default_hypothesis': 'Adaptive retrieval unggul pada multi-hop dan no-evidence (retry + abstain), setara pada easy, dengan biaya per kualitas lebih tinggi.',
        'variants': [
            {'id': 'A6-fixed', 'label': 'Fixed', 'overrides': {'adaptive': False}},
            {'id': 'A6-adaptive', 'label': 'Adaptive', 'overrides': {'adaptive': True}},
        ],
    },
    {
        'id': 'A7', 'name': 'Budget token/konteks', 'base': 'B3',
        'variable': 'context_tokens', 'measures': 'Pareto kualitas, p95 latensi, biaya',
        'default_hypothesis': 'Budget 6k token menaikkan evidence recall tetapi dengan gain menurun (diminishing returns) dan p95 latensi lebih tinggi; 2k cukup untuk slice easy.',
        'variants': [
            {'id': 'A7-2k', 'label': '2k token budget', 'overrides': {'context_tokens': 2000, 'k': 10}},
            {'id': 'A7-6k', 'label': '6k token budget', 'overrides': {'context_tokens': 6000, 'k': 10}},
        ],
    },
]


def get_config(config_id):
    for item in CONFIGS:
        if item['id'] == config_id:
            return item
    raise KeyError(f'Konfigurasi tidak dikenal: {config_id}')


def get_ablation(ablation_id):
    for item in ABLATIONS:
        if item['id'] == ablation_id:
            return item
    raise KeyError(f'Ablation tidak dikenal: {ablation_id}')


def build_spec(config_id, overrides=None):
    spec = deepcopy(DEFAULT_SPEC)
    spec.update(get_config(config_id)['spec'])
    spec.update(overrides or {})
    return spec


def resolve_variant(variant_id):
    """Kembalikan (ablation, variant, spec) untuk id varian seperti 'A2-hybrid'."""
    for ablation in ABLATIONS:
        for variant in ablation['variants']:
            if variant['id'] == variant_id:
                return ablation, variant, build_spec(ablation['base'], variant['overrides'])
    raise KeyError(f'Varian tidak dikenal: {variant_id}')
