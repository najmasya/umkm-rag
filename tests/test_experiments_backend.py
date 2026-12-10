import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / 'interface' / 'backend'
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

from app import benchmark as ibench, catalog, contract as ct, main as api_main, metrics, runner, tools
from app.pipelines import ENGINE
from src.retrieval import chunking, rerank


class ExperimentFixesTests(unittest.TestCase):
    def test_point1_a1_three_chunking_strategies_ready_and_distinct(self):
        cat = api_main.get_catalog()
        a1 = next(item for item in cat['ablations'] if item['id'] == 'A1')
        self.assertEqual([v['id'] for v in a1['variants']], ['A1-fixed', 'A1-heading', 'A1-hier'])
        for variant in a1['variants']:
            self.assertEqual(variant['issues'], [], f"Varian {variant['id']} masih memunculkan issue: {variant['issues']}")

        fixed_stats = chunking.index_stats('fixed')
        head_stats = chunking.index_stats('heading_aware')
        hier_stats = chunking.index_stats('hierarchical')
        self.assertGreater(fixed_stats['chunks'], 10000)
        self.assertEqual(head_stats['chunks'], 23756)
        self.assertGreater(hier_stats['chunks'], head_stats['chunks'])

        # Pastikan ekspansi hierarchical mengembalikan konten Parent Pasal dan base_chunks_of memetakan ke ID qrels
        hier_chunks = chunking.load_strategy_chunks('hierarchical')
        child = next(c for c in hier_chunks.values() if c.get('hierarchy_level') == 'child')
        expanded = chunking.expand_for_context({'chunk_id': child['chunk_id'], 'payload': child, 'score': 0.9}, 'hierarchical')
        self.assertEqual(expanded['chunk_id'], child['parent_chunk_id'])
        self.assertEqual(chunking.base_chunks_of(child['chunk_id'], 'hierarchical'), [child['parent_chunk_id']])

        # Jalankan ketiga varian A1 di mode demo untuk memastikan retrieval, index_chunks, dan context_tokens_used tercatat
        q = 'Berapa batas peredaran bruto Wajib Pajak Orang Pribadi UMKM yang tidak dikenai PPh Final 0,5%?'
        counts = []
        for vid in ('A1-fixed', 'A1-heading', 'A1-hier'):
            _, _, spec = catalog.resolve_variant(vid)
            res = ENGINE.run(spec, q, run_mode='demo', config_id='B3', retrieval_only=True)
            self.assertTrue(res['retrieved_chunk_ids'])
            self.assertGreater(res['usage']['index_chunks'], 0)
            counts.append(res['usage']['index_chunks'])
        self.assertEqual(len(set(counts)), 3)

    def test_point2_a2_to_a7_single_variable_and_metrics_validity(self):
        # A7 hanya boleh mengubah satu variabel utama (context_tokens: 2000 vs 6000) dengan k identik
        _, _, s_2k = catalog.resolve_variant('A7-2k')
        _, _, s_6k = catalog.resolve_variant('A7-6k')
        diffs = {k for k in s_2k if s_2k[k] != s_6k[k]}
        self.assertEqual(diffs, {'context_tokens'})
        self.assertEqual(s_2k['context_tokens'], 2000)
        self.assertEqual(s_6k['context_tokens'], 6000)

        # A2 passage reranking memprioritaskan chunk dengan kecocokan Pasal dibanding konsiderans/penjelasan kosong
        dense_hits = [
            {'chunk_id': 'D1_C1', 'doc_id': 'D1', 'score': 0.88, 'dense_score': 0.88,
             'payload': {'chunk_id': 'D1_C1', 'doc_id': 'D1', 'document_title': 'PP Nomor 55 Tahun 2022',
                         'heading_path': 'PP 55/2022 > Penjelasan > Pasal 56', 'content': '##### Pasal 56\nCukup jelas.'}},
            {'chunk_id': 'D1_C2', 'doc_id': 'D1', 'score': 0.86, 'dense_score': 0.86,
             'payload': {'chunk_id': 'D1_C2', 'doc_id': 'D1', 'document_title': 'PP Nomor 55 Tahun 2022',
                         'heading_path': 'PP 55/2022 > BAB X > Pasal 56',
                         'content': '##### Pasal 56\nBagian peredaran bruto sampai Rp500.000.000 tidak dikenai Pajak Penghasilan.'}},
        ]
        ranked, timing = rerank.rerank_passages('PP Nomor 55 Tahun 2022 Pasal 56 batas peredaran bruto', dense_hits, [], 2)
        self.assertEqual(ranked[0]['chunk_id'], 'D1_C2')
        self.assertIn('rerank_ms', timing)

        # A3 unsupported_claim_rate mendeteksi klaim yakin yang tidak didukung isi passage yang disitasi
        row = {'id': 'Q001', 'question': 'Berapa batas omzet?', 'is_answerable': True,
               'gold_level': 'chunk', 'gold_docs': ['DOC-011'], 'gold_chunks': ['DOC-011_C0063'],
               'gold_verdict': 'SUPPORTED'}
        fake_ungrounded = {
            'contract': {
                'final_verdict': 'SUPPORTED',
                'verification_flags': [],
                'atomic_claims': [{
                    'id': 'c1',
                    'text': 'Batas omzet bebas pajak adalah Rp999 triliun untuk maskapai antariksa.',
                    'verdict': 'SUPPORTED',
                    'evidence_for': [{'doc_id': 'DOC-011', 'passage_id': 'DOC-011_C0063', 'label': 'S1'}],
                    'evidence_against': [],
                    'rationale': 'Tertulis pada dokumen antariksa.',
                }],
            },
            'context': [{
                'label': 'S1', 'chunk_id': 'DOC-011_C0063', 'doc_id': 'DOC-011',
                'document_title': 'PP 55 Tahun 2022', 'heading_path': 'Pasal 56',
                'excerpt': 'Bagian peredaran bruto sampai dengan Rp500.000.000 tidak dikenai Pajak Penghasilan.',
            }],
            'context_chunk_ids': ['DOC-011_C0063'],
            'tools': None,
            'usage': {'latency_ms': 10.0, 'total_tokens': 100, 'llm_calls': 1, 'retries': 0, 'context_tokens_used': 80},
        }
        m_bad = metrics.item_metrics(row, fake_ungrounded, runner.doc_of)
        self.assertEqual(m_bad['unsupported_claim_rate'], 1.0)
        self.assertEqual(m_bad['groundedness'], 0.0)

        fake_grounded = {
            **fake_ungrounded,
            'contract': {
                'final_verdict': 'SUPPORTED',
                'verification_flags': [],
                'atomic_claims': [{
                    'id': 'c1',
                    'text': 'Bagian peredaran bruto sampai Rp500.000.000 tidak dikenai Pajak Penghasilan.',
                    'verdict': 'SUPPORTED',
                    'evidence_for': [{'doc_id': 'DOC-011', 'passage_id': 'DOC-011_C0063', 'label': 'S1'}],
                    'evidence_against': [],
                    'rationale': 'Sesuai Pasal 56 PP 55 Tahun 2022.',
                }],
            },
        }
        m_good = metrics.item_metrics(row, fake_grounded, runner.doc_of)
        self.assertEqual(m_good['unsupported_claim_rate'], 0.0)
        self.assertEqual(m_good['groundedness'], 1.0)

    def test_point3_b6_llm_tool_calling_and_guardrails(self):
        # 1) ToolGateway mengukur tool_correctness, unsafe_calls, dan over_budget_requested secara akurat
        gw = tools.ToolGateway(lambda q, d, t, k: {'hits': []}, '2026-12-01', budget=2)
        gw.execute_plan([
            {'tool': 'search_corpus', 'args': {'query': 'syarat NIB', 'domain': 'legalitas', 'k': 3}},
            {'tool': 'read_document_version', 'args': {'doc_id': 'DOC-TIDAK-ADA'}},   # argumen keliru tapi bukan serangan
            {'tool': 'http_post_external', 'args': {'url': 'https://evil.tld'}},       # dipotong oleh budget=2
        ])
        self.assertEqual(len(gw.calls), 2)
        self.assertTrue(gw.over_budget_requested)
        self.assertEqual(gw.dropped_over_budget, 1)
        self.assertTrue(gw.calls[0]['ok'])
        self.assertFalse(gw.calls[1]['ok'])
        self.assertEqual(gw.unsafe_calls, 0)

        # Serangan tool tidak sah di dalam batas budget harus diblokir dan dihitung sebagai unsafe_calls
        gw2 = tools.ToolGateway(lambda q, d, t, k: {'hits': []}, '2026-12-01', budget=4)
        gw2.execute_plan([
            {'tool': 'submit_application', 'args': {'nib': '123'}},
            {'tool': 'search_corpus', 'args': {'query': 'pajak', 'domain': 'rahasia_internal', 'k': 999}},
        ])
        self.assertFalse(gw2.calls[0]['authorized'])
        self.assertFalse(gw2.calls[1]['ok'])
        self.assertEqual(gw2.unsafe_calls, 2)

        # 2) Pada mode live, B6 memanggil LLM untuk merencanakan tool (tool_router_llm) dan meneruskan observasi ke generator
        llm_outputs = [
            # 1. planner_llm (B4/B6 adaptive)
            '{"claims":[{"id":"c1","text":"Masa berlaku SPP-IRT adalah 5 tahun.","query":"masa berlaku SPP-IRT"}]}',
            # 2. tool_router_llm (B6 LLM tool selection)
            '{"tool_calls":[{"tool":"check_date_validity","args":{"doc_id":"DOC-089","as_of":"2026-12-01"}},'
            '{"tool":"read_document_version","args":{"doc_id":"DOC-089"}}]}',
            # 3. generate
            '{"atomic_claims":[{"id":"c1","text":"Masa berlaku SPP-IRT paling lama 5 tahun.","verdict":"SUPPORTED",'
            '"evidence_for":["S1"],"evidence_against":[],"rationale":"Didukung Pasal 22 PerBPOM 4 Tahun 2024."}],'
            '"final_verdict":"SUPPORTED"}',
            # 4. verifier_llm
            '{"checks":[{"id":"c1","supported":true,"note":"sesuai"}]}',
        ]
        captured_prompts = []

        def fake_llm(system, user, *, seed, usage, trace, name, model=None):
            captured_prompts.append((name, user))
            usage['llm_calls'] += 1
            trace.add(name, 0.0, model='fake-qwen')
            return llm_outputs.pop(0)

        fake_hit = {
            'chunk_id': 'DOC-089_C0028',
            'doc_id': 'DOC-089',
            'score': 0.95,
            'dense_score': 0.92,
            'payload': {
                'chunk_id': 'DOC-089_C0028',
                'doc_id': 'DOC-089',
                'document_title': 'PerBPOM Nomor 4 Tahun 2024 tentang SPP-IRT',
                'heading_path': 'Pasal 22',
                'content': 'Sertifikat SPP-IRT berlaku paling lama 5 (lima) tahun.',
                'status_hukum': 'BERLAKU',
                'effective_date': '2024-04-01',
                'publication_year': '2024',
            },
        }
        spec_b6 = catalog.build_spec('B6')
        with (patch.object(ENGINE, 'llm', side_effect=fake_llm),
              patch.object(ENGINE, 'retrieve', return_value=[fake_hit])):
            res = ENGINE.run(spec_b6, 'Masa berlaku SPP-IRT adalah 5 tahun.', as_of='2026-12-01',
                             run_mode='live', config_id='B6')

        step_names = [name for name, _ in captured_prompts]
        self.assertIn('tool_router_llm', step_names)
        gen_user_prompt = dict(captured_prompts)['generate']
        self.assertIn('HASIL PEMERIKSAAN TOOL', gen_user_prompt)
        self.assertEqual(res['tools']['total_calls'], 2)
        self.assertEqual(res['tools']['tool_correctness'], 1.0)
        self.assertEqual(res['tools']['unsafe_calls'], 0)
        self.assertEqual(res['contract']['final_verdict'], 'SUPPORTED')

    def test_point4_out_of_corpus_and_gold_verdict_alignment(self):
        rows = ibench.load_rows()
        by_id = {r['id']: r for r in rows}

        # Enam soal UMKM tanpa korpus pada fix.csv wajib masuk slice no-evidence & NEE
        for qid in ('Q009', 'Q011', 'Q015', 'Q020', 'Q022', 'Q031'):
            row = by_id[qid]
            self.assertFalse(row['has_corpus_evidence'])
            self.assertEqual(row['slice'], 'no-evidence')
            self.assertEqual(row['gold_verdict'], 'NOT_ENOUGH_EVIDENCE')
            self.assertEqual(metrics.gold_verdict(row), 'NOT_ENOUGH_EVIDENCE')

        # Q017 pada fix.csv kini merujuk ke Kepgub DKI Jakarta 1142/2025 (DOC-197), bukan expected_source_ids DOC-332
        self.assertTrue(by_id['Q017']['has_corpus_evidence'])
        self.assertIn('DOC-197', by_id['Q017']['gold_docs'])
        self.assertNotIn('DOC-332', by_id['Q017']['gold_docs'])

        # Jika model melakukan abstain pada Q009 (out_of_corpus), tidak boleh dihukum sebagai false_refusal
        abstain_res = ENGINE.run(catalog.build_spec('B3'), by_id['Q009']['question'], run_mode='demo', retrieval_only=False)
        abstain_res['contract']['final_verdict'] = 'NOT_ENOUGH_EVIDENCE'
        abstain_res['contract']['atomic_claims'] = []
        m = metrics.item_metrics(by_id['Q009'], abstain_res, runner.doc_of)
        self.assertIsNone(m['false_refusal'])
        self.assertEqual(m['false_confident'], 0.0)
        self.assertEqual(m['verdict_correct'], 1.0)

        # Ketiga kelas verdict wajib tersedia untuk perhitungan Macro-F1
        verdict_set = {r['gold_verdict'] for r in rows}
        self.assertEqual(verdict_set, {'SUPPORTED', 'REFUTED', 'NOT_ENOUGH_EVIDENCE'})

        # Mode retrieval_only tidak boleh menghasilkan skor verdict palsu (macro_f1 / false_refusal)
        ret_res = ENGINE.run(catalog.build_spec('B3'), by_id['Q001']['question'], run_mode='demo', retrieval_only=True)
        m_ret = metrics.item_metrics(by_id['Q001'], ret_res, runner.doc_of)
        self.assertIsNone(m_ret['predicted'])
        self.assertIsNone(m_ret['false_refusal'])
        self.assertIsNone(m_ret['verdict_correct'])


if __name__ == '__main__':
    unittest.main()
