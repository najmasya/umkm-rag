import re
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import numpy as np

from src import rag


class FakeTokenizer:
    def encode(self, text, **kwargs):
        return re.findall(r'\S+', text) + ['<eos>']

    def __call__(self, text, **kwargs):
        return {'offset_mapping': [match.span() for match in re.finditer(r'\S+', text)]}


class RagTests(unittest.TestCase):
    def setUp(self):
        self.settings = rag.config(SimpleNamespace())
        self.model = Mock(tokenizer=FakeTokenizer(), max_seq_length=6)
        self.model.get_sentence_embedding_dimension.return_value = 2
        self.model.encode.side_effect = lambda texts, **kwargs: (
            np.array([1., 0.]) if isinstance(texts, str) else np.tile([1., 0.], (len(texts), 1))
        )

    def test_build_preserves_original_long_chunk(self):
        chunk = {'chunk_id': 'DOC-001_C0001', 'doc_id': 'DOC-001',
                 'content': 'satu dua tiga empat lima enam tujuh', 'status_hukum': 'BERLAKU'}
        with (patch.object(rag, 'load_chunks', return_value={chunk['chunk_id']: chunk}),
              patch.object(rag, 'corpus_hash', return_value='digest'),
              patch.object(rag, 'embedder', return_value=self.model),
              patch.object(rag, 'manifest_path'), patch.object(rag, 'save') as save,
              patch.object(rag, 'print', create=True),
              patch.object(rag, 'http', return_value={'result': {'collections': []}}) as request):
            rag.build(SimpleNamespace(rebuild=False))

        windows = self.model.encode.call_args.args[0]
        self.assertEqual(' '.join(w.removeprefix('passage: ') for w in windows), chunk['content'])
        self.assertTrue(all(len(self.model.tokenizer.encode(w)) <= self.model.max_seq_length for w in windows))
        batch = request.call_args.args[1]['points']
        self.assertEqual(len(batch), 1)
        self.assertEqual(batch[0]['payload'], chunk)
        self.assertEqual(save.call_args.args[1]['long_chunks'], 1)

    def test_retrieve_filters_and_scores_by_chunk_id(self):
        args = SimpleNamespace(k=3, min_score=0.7, mode='dense',
                               topic='Ketenagakerjaan', status_hukum='BERLAKU')
        hits = [{'payload': {'chunk_id': name}, 'score': 0.9}
                for name in ('different', 'DOC-383_C0001')]
        with patch.object(rag, 'http', return_value={'result': {'points': hits}}) as request:
            found, _ = rag.retrieve(self.settings, self.model, 'UMP Sumbar 2025?', args)
        body = request.call_args.args[1]
        self.assertEqual(body['score_threshold'], 0.7)
        self.assertEqual(body['filter']['must'], [
            {'key': 'topic', 'match': {'value': 'Ketenagakerjaan'}},
            {'key': 'status_hukum', 'match': {'value': 'BERLAKU'}},
        ])
        self.assertEqual(rag.chunk_metrics({'DOC-383_C0001'}, found, args.k), {
            'precision_at_k': 1 / 3, 'recall_at_k': 1.0, 'mrr_at_k': 0.5, 'hit_at_k': 1,
        })

    def test_generate_links_labels_to_chunks(self):
        payload = {'chunk_id': 'DOC-383_C0001', 'doc_id': 'DOC-383',
                   'document_title': 'UMP Sumatera Barat', 'content': 'UMP sebesar Rp2.811.449,00.'}
        tokenizer = Mock()
        tokenizer.apply_chat_template.return_value = [1, 2]
        fake_transformers = SimpleNamespace(AutoTokenizer=Mock())
        fake_transformers.AutoTokenizer.from_pretrained.return_value = tokenizer
        with (patch.dict('sys.modules', {'transformers': fake_transformers}),
              patch.object(rag, 'http', return_value={'message': {'content': 'Rp2.811.449,00 [S1]'}}) as request):
            result = rag.generate(self.settings, 'Berapa UMP?', [{'payload': payload}])
        prompt = request.call_args.args[1]['messages'][-1]['content']
        self.assertIn('[S1]\nchunk_id: DOC-383_C0001', prompt)
        self.assertEqual(result['sources'][0]['chunk_id'], 'DOC-383_C0001')
        self.assertEqual(rag.generate(self.settings, 'Berapa UMP?', [])['response'], rag.NO_CONTEXT)
