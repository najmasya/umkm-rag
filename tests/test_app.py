import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from src import rag

APP = Path(__file__).resolve().parents[1] / 'app.py'


class StreamlitTests(unittest.TestCase):
    def test_verify_mode_renders_contract_and_clears_history(self):
        payload = {'chunk_id': 'DOC-001_C0001', 'doc_id': 'DOC-001',
                   'document_title': 'Peraturan UMKM', 'content': 'Kutipan peraturan.'}
        contract = {
            'claim': 'Klaim UMKM?',
            'as_of': '2026-11-28',
            'atomic_claims': [{
                'id': 'c1',
                'text': 'Klaim atomik UMKM',
                'verdict': 'SUPPORTED',
                'evidence_for': [{'doc_id': 'DOC-001', 'passage_id': 'DOC-001_C0001', 'valid_time': '2021-02-02'}],
                'evidence_against': [],
                'rationale': 'Didukung dokumen.',
            }],
            'final_verdict': 'SUPPORTED',
            'abstain_reason': None,
            'clarification_needed': None,
            'verification_flags': [],
        }
        result = {'contract': contract, 'sources': [{'label': '[S1]', **rag.source_info(payload)}]}
        with (patch.object(rag, 'check_index'), patch.object(rag, 'embedder'),
              patch.object(rag, 'retrieve', return_value=([{'payload': payload}], {})) as retrieve,
              patch.object(rag, 'verify', return_value=result) as verify_mock):
            app = AppTest.from_file(str(APP)).run()
            app.text_input[0].set_value('Ketenagakerjaan')
            app.chat_input[0].set_value('Klaim UMKM?').run()

            self.assertFalse(app.exception)
            self.assertEqual(len(app.chat_message), 2)
            self.assertTrue(app.success)
            self.assertIn('SUPPORTED', app.success[0].value)
            self.assertIn('Dokumen rujukan (1)', [e.label for e in app.expander])
            self.assertIn('Kutipan peraturan.', [text.value for text in app.text])
            retrieve.assert_called_once()
            self.assertEqual(retrieve.call_args.args[3].topic, 'Ketenagakerjaan')
            verify_mock.assert_called_once()

            app.button[0].click().run()
            self.assertFalse(app.chat_message)

    def test_chat_mode_renders_source(self):
        payload = {'chunk_id': 'DOC-001_C0001', 'doc_id': 'DOC-001',
                   'document_title': 'Peraturan UMKM', 'content': 'Kutipan peraturan.'}
        result = {'response': 'Jawaban [S1]', 'sources': [{'label': '[S1]', **rag.source_info(payload)}]}
        with (patch.object(rag, 'check_index'), patch.object(rag, 'embedder'),
              patch.object(rag, 'retrieve', return_value=([{'payload': payload}], {})),
              patch.object(rag, 'generate', return_value=result)):
            app = AppTest.from_file(str(APP)).run()
            app.selectbox[0].set_value('Tanya Jawab (Chat RAG)').run()
            app.chat_input[0].set_value('Pertanyaan UMKM?').run()

            self.assertFalse(app.exception)
            self.assertEqual(len(app.chat_message), 2)
            self.assertIn('Dokumen rujukan (1)', [e.label for e in app.expander])
            self.assertIn('Kutipan peraturan.', [text.value for text in app.text])

    def test_missing_index_shows_error_without_loading_model(self):
        with (patch.object(rag, 'check_index', side_effect=ValueError('Manifest indeks tidak ditemukan.')),
              patch.object(rag, 'embedder') as embedder):
            app = AppTest.from_file(str(APP)).run()
            app.chat_input[0].set_value('Pertanyaan UMKM?').run()

        self.assertFalse(app.exception)
        self.assertIn('Manifest indeks tidak ditemukan.', app.error[0].value)
        embedder.assert_not_called()
