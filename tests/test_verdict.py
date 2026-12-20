import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from src import prompting, verdict


class VerdictTests(unittest.TestCase):
    def setUp(self):
        self.sources = [
            {
                'label': '[S1]',
                'chunk_id': 'DOC-128_C0001_11',
                'doc_id': 'DOC-128',
                'publication_year': '2023',
                'effective_date': '2023-05-01',
                'status_hukum': 'BERLAKU',
            }
        ]

    def test_aggregate_verdict_rules(self):
        self.assertEqual(verdict.aggregate_verdict([]), 'NOT_ENOUGH_EVIDENCE')
        self.assertEqual(
            verdict.aggregate_verdict([{'verdict': 'SUPPORTED'}, {'verdict': 'SUPPORTED'}]),
            'SUPPORTED',
        )
        self.assertEqual(
            verdict.aggregate_verdict([{'verdict': 'SUPPORTED'}, {'verdict': 'REFUTED'}]),
            'REFUTED',
        )
        self.assertEqual(
            verdict.aggregate_verdict([{'verdict': 'SUPPORTED'}, {'verdict': 'NOT_ENOUGH_EVIDENCE'}]),
            'NOT_ENOUGH_EVIDENCE',
        )

    def test_finalize_verification_grounds_valid_json_with_code_fence(self):
        payload = {
            'claim': 'UMK bisa memakai jalur Self-Declare.',
            'as_of': '2026-11-28',
            'atomic_claims': [
                {
                    'id': 'c1',
                    'text': 'Usaha Mikro dan Kecil dapat menggunakan jalur Self-Declare.',
                    'verdict': 'SUPPORTED',
                    'evidence_for': [{'doc_id': 'DOC-128', 'passage_id': 'DOC-128_C0001_11'}],
                    'evidence_against': [],
                    'rationale': 'Tercantum pada pedoman sertifikasi halal.',
                }
            ],
            'final_verdict': 'SUPPORTED',
            'abstain_reason': None,
            'clarification_needed': None,
            'verification_flags': [],
        }
        raw = f'<think>cek</think>\n```json\n{json.dumps(payload)}\n```'
        contract, meta = verdict.finalize_verification(raw, payload['claim'], '2026-11-28', self.sources)
        self.assertTrue(meta['valid_json'])
        self.assertTrue(meta['grounded'])
        self.assertEqual(contract['final_verdict'], 'SUPPORTED')
        self.assertEqual(contract['atomic_claims'][0]['evidence_for'][0]['passage_id'], 'DOC-128_C0001_11')

    def test_finalize_verification_downgrades_fabricated_citation(self):
        payload = {
            'claim': 'Klaim tanpa bukti nyata.',
            'as_of': '2026-11-28',
            'atomic_claims': [
                {
                    'id': 'c1',
                    'text': 'Klaim palsu.',
                    'verdict': 'SUPPORTED',
                    'evidence_for': [{'doc_id': 'DOC-999', 'passage_id': 'DOC-999_C0001'}],
                    'evidence_against': [],
                    'rationale': 'Mengarang sumber.',
                }
            ],
            'final_verdict': 'SUPPORTED',
        }
        contract, meta = verdict.finalize_verification(json.dumps(payload), payload['claim'], '2026-11-28', self.sources)
        self.assertFalse(meta['grounded'])
        self.assertTrue(meta['downgraded'])
        self.assertEqual(meta['dropped_evidence'], 1)
        self.assertEqual(contract['final_verdict'], 'NOT_ENOUGH_EVIDENCE')
        self.assertIsNotNone(contract['abstain_reason'])

    def test_finalize_verification_blocks_forbidden_labels_and_invalid_json(self):
        raw_forbidden = json.dumps({
            'claim': 'Status izin',
            'atomic_claims': [{'id': 'c1', 'text': 'Status', 'verdict': 'Compliant', 'evidence_for': []}],
            'final_verdict': 'Approved',
        })
        contract, _ = verdict.finalize_verification(raw_forbidden, 'Status izin', '2026-11-28', self.sources)
        self.assertEqual(contract['final_verdict'], 'NOT_ENOUGH_EVIDENCE')

        contract_bad, meta_bad = verdict.finalize_verification('bukan json', 'Klaim', '2026-11-28', self.sources)
        self.assertFalse(meta_bad['valid_json'])
        self.assertEqual(contract_bad['final_verdict'], 'NOT_ENOUGH_EVIDENCE')

    def test_finalize_verification_no_retrieval_b0_mode(self):
        raw = json.dumps({
            'claim': 'UMK wajib NIB.',
            'atomic_claims': [{'id': 'c1', 'text': 'UMK wajib NIB.', 'verdict': 'SUPPORTED', 'rationale': 'Pengetahuan umum.'}],
            'final_verdict': 'SUPPORTED',
        })
        contract, meta = verdict.finalize_verification(raw, 'UMK wajib NIB.', '2026-11-28', [], require_evidence=False)
        self.assertTrue(meta['valid_json'])
        self.assertEqual(contract['final_verdict'], 'SUPPORTED')

    def test_verifier_prompt_loads(self):
        prompt = prompting.load_system_prompt('verifier', 'v1')
        self.assertEqual(prompt['id'], 'verifier')
        self.assertEqual(prompt['version'], 'v1')
        self.assertIn('SUPPORTED', prompt['text'])
        self.assertIn('NOT_ENOUGH_EVIDENCE', prompt['text'])


if __name__ == '__main__':
    unittest.main()
