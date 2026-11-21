import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from src import rag


APP = Path(__file__).resolve().parents[1] / 'app.py'


class StreamlitTests(unittest.TestCase):
    def test_chat_renders_source_and_clears_history(self):
        payload = {'chunk_id': 'DOC-001_C0001', 'doc_id': 'DOC-001',
                   'document_title': 'Peraturan UMKM', 'content': 'Kutipan peraturan.'}
        result = {'response': 'Jawaban [S1]', 'sources': [{'label': '[S1]', **rag.source_info(payload)}]}
        with (patch.object(rag, 'check_index'), patch.object(rag, 'embedder'),
              patch.object(rag, 'retrieve', return_value=([{'payload': payload}], {})) as retrieve,
              patch.object(rag, 'generate', return_value=result)):
            app = AppTest.from_file(str(APP)).run()
            app.text_input[0].set_value('Ketenagakerjaan')
            app.chat_input[0].set_value('Pertanyaan UMKM?').run()

            self.assertFalse(app.exception)
            self.assertEqual(len(app.chat_message), 2)
            self.assertEqual(app.expander[0].label, 'Dokumen rujukan (1)')
            self.assertIn('Kutipan peraturan.', [text.value for text in app.text])
            retrieve.assert_called_once()
            self.assertEqual(retrieve.call_args.args[3].topic, 'Ketenagakerjaan')

            app.button[0].click().run()
            self.assertFalse(app.chat_message)

    def test_missing_index_shows_error_without_loading_model(self):
        with (patch.object(rag, 'check_index', side_effect=ValueError('Manifest indeks tidak ditemukan.')),
              patch.object(rag, 'embedder') as embedder):
            app = AppTest.from_file(str(APP)).run()
            app.chat_input[0].set_value('Pertanyaan UMKM?').run()

        self.assertFalse(app.exception)
        self.assertIn('Manifest indeks tidak ditemukan.', app.error[0].value)
        embedder.assert_not_called()
