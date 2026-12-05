import unittest
from types import SimpleNamespace

from src import citations, prompting, rag
from src.retrieval import filters, hybrid, keyword, metadata, rerank


class RetrievalTests(unittest.TestCase):
    def test_tokenize_keeps_compound_terms_searchable(self):
        self.assertEqual(keyword.tokenize('SPP-IRT NIB KBLI'), ['spp', 'irt', 'nib', 'kbli'])

    def test_tokenize_normalizes_ocr_numbers(self):
        self.assertEqual(
            keyword.tokenize('Rp5OO.OOO.OOO dan 0,5o/o'),
            ['rp', '500', '000', '000', 'dan', '0', '5'],
        )

    def test_bm25_search_respects_filters(self):
        chunks = [
            {'chunk_id': 'A', 'doc_id': 'D1', 'document_title': 'Pajak',
             'content': 'pajak UMKM NIB'},
            {'chunk_id': 'B', 'doc_id': 'D2', 'document_title': 'Izin',
             'content': 'izin usaha'},
            {'chunk_id': 'C', 'doc_id': 'D3', 'document_title': 'Halal',
             'content': 'sertifikat halal'},
            {'chunk_id': 'D', 'doc_id': 'D4', 'document_title': 'Ekspor',
             'content': 'dokumen ekspor'},
            {'chunk_id': 'E', 'doc_id': 'D5', 'document_title': 'Pangan',
             'content': 'keamanan pangan'},
        ]
        index = keyword.BM25Index(chunks)
        hits, _ = index.search('NIB', 5)
        self.assertEqual([hit['payload']['chunk_id'] for hit in hits], ['A'])
        self.assertEqual(index.search('NIB', 5, allowed_doc_ids={'D2'})[0], [])
        hits, _ = index.search('izin', 5, chunk_filter=lambda chunk: chunk['doc_id'] == 'D2')
        self.assertEqual([hit['payload']['chunk_id'] for hit in hits], ['B'])

    def test_reciprocal_rank_fusion_combines_and_deduplicates(self):
        dense_hits = [
            {'payload': {'chunk_id': 'A', 'doc_id': 'D1'}, 'score': 0.9, 'dense_score': 0.9},
            {'payload': {'chunk_id': 'B', 'doc_id': 'D2'}, 'score': 0.8, 'dense_score': 0.8},
        ]
        keyword_hits = [
            {'payload': {'chunk_id': 'A', 'doc_id': 'D1'}, 'score': 4.0, 'keyword_score': 4.0},
            {'payload': {'chunk_id': 'C', 'doc_id': 'D3'}, 'score': 3.0, 'keyword_score': 3.0},
        ]
        ordered, timing = hybrid.reciprocal_rank_fusion(dense_hits, keyword_hits, 2)
        self.assertEqual([hit['chunk_id'] for hit in ordered], ['A', 'B'])
        self.assertEqual(ordered[0]['retrieval_sources'], ['dense', 'keyword'])
        self.assertEqual(ordered[0]['dense_score'], 0.9)
        self.assertEqual(ordered[0]['keyword_score'], 4.0)
        self.assertIn('fusion_ms', timing)

    def test_diversify_limits_chunks_per_doc(self):
        hits = [
            {'chunk_id': 'A', 'doc_id': 'D1', 'payload': {}},
            {'chunk_id': 'B', 'doc_id': 'D1', 'payload': {}},
            {'chunk_id': 'C', 'doc_id': 'D2', 'payload': {}},
            {'chunk_id': 'D', 'doc_id': 'D1', 'payload': {}},
        ]
        ordered = rerank.diversify(hits, 2, 1)
        self.assertEqual([hit['chunk_id'] for hit in ordered], ['A', 'C'])

    def test_document_fusion_ranks_fused_documents(self):
        dense_hits = [
            {'chunk_id': 'A', 'doc_id': 'D1', 'payload': {'chunk_id': 'A', 'doc_id': 'D1'},
             'score': 0.9, 'dense_score': 0.9},
            {'chunk_id': 'B', 'doc_id': 'D1', 'payload': {'chunk_id': 'B', 'doc_id': 'D1'},
             'score': 0.8, 'dense_score': 0.8},
            {'chunk_id': 'C', 'doc_id': 'D2', 'payload': {'chunk_id': 'C', 'doc_id': 'D2'},
             'score': 0.7, 'dense_score': 0.7},
        ]
        keyword_hits = [
            {'chunk_id': 'A', 'doc_id': 'D1', 'payload': {'chunk_id': 'A', 'doc_id': 'D1'},
             'score': 5.0, 'keyword_score': 5.0},
            {'chunk_id': 'D', 'doc_id': 'D3', 'payload': {'chunk_id': 'D', 'doc_id': 'D3'},
             'score': 4.0, 'keyword_score': 4.0},
        ]
        ordered, timing = rerank.fuse_documents(dense_hits, keyword_hits, 3)
        self.assertEqual([hit['chunk_id'] for hit in ordered], ['A', 'D', 'C'])
        self.assertEqual(ordered[0]['retrieval_sources'], ['dense', 'keyword'])
        self.assertEqual(ordered[0]['dense_score'], 0.9)
        self.assertEqual(ordered[0]['keyword_score'], 5.0)
        self.assertIn('fusion_ms', timing)

    def test_document_fusion_boosts_primary_documents(self):
        dense_hits = [
            {'chunk_id': 'A', 'doc_id': 'D1', 'payload': {'chunk_id': 'A', 'doc_id': 'D1'},
             'score': 1.0, 'dense_score': 1.0},
            {'chunk_id': 'B', 'doc_id': 'D2', 'payload': {'chunk_id': 'B', 'doc_id': 'D2'},
             'score': 0.95, 'dense_score': 0.95},
        ]
        documents = {
            'D1': {'document_type': 'Dokumen Panduan/Informasi'},
            'D2': {'document_type': 'Peraturan Pemerintah'},
        }
        ordered, _ = rerank.fuse_documents(
            dense_hits, [], 2, documents=documents, primary_boost=1.1,
        )
        self.assertEqual([hit['doc_id'] for hit in ordered], ['D2', 'D1'])

    def test_metadata_domain_and_document_filters(self):
        documents = {
            'D1': {'domain': 'pajak', 'issuing_institution': 'Direktorat Jenderal Pajak',
                   'publication_year': 2025},
            'D2': {'domain': 'ketenagakerjaan', 'issuing_institution': 'Kementerian Ketenagakerjaan',
                   'publication_year': 2024},
        }
        self.assertEqual(metadata.domain_from_path('corpus/pajak/aturan.pdf'), 'pajak')
        self.assertEqual(metadata.resolve_domain('Pajak'), 'pajak')
        self.assertEqual(metadata.doc_ids_for_filters(
            domain='Pajak', instansi='pajak', tahun='2025', documents=documents,
        ), {'D1'})
        self.assertEqual(metadata.normalize_year(2025.0), '2025')
        with self.assertRaises(ValueError):
            metadata.resolve_domain('tidak-ada')
        with self.assertRaises(ValueError):
            metadata.normalize_year('25', strict=True)

    def test_build_filter_uses_topic_status_and_document_ids(self):
        documents = {
            'D1': {'domain': 'pajak', 'issuing_institution': 'DJP', 'publication_year': 2025},
            'D2': {'domain': 'ketenagakerjaan', 'issuing_institution': 'Kemnaker',
                   'publication_year': 2024},
        }
        args = SimpleNamespace(topic='Ketenagakerjaan', status_hukum='berlaku', domain='Pajak',
                               instansi='', tahun='2025')
        query_filter, allowed = filters.build_filter(args, documents)
        self.assertEqual(allowed, {'D1'})
        self.assertEqual(query_filter['must'], [
            {'key': 'topic', 'match': {'value': 'Ketenagakerjaan'}},
            {'key': 'status_hukum', 'match': {'value': 'BERLAKU'}},
            {'key': 'doc_id', 'match': {'any': ['D1']}},
        ])
        self.assertFalse(filters.chunk_matches(args, {'topic': 'Pajak', 'status_hukum': 'BERLAKU'}))

    def test_build_filter_sentinel_when_no_document_matches(self):
        args = SimpleNamespace(topic='', status_hukum='', domain='halal', instansi='', tahun='')
        query_filter, allowed = filters.build_filter(args, {})
        self.assertEqual(allowed, set())
        self.assertEqual(query_filter['must'], [
            {'key': 'doc_id', 'match': {'any': [filters.NO_MATCH]}},
        ])

    def test_citation_validation_and_strict_abstain(self):
        sources = [{'label': '[S1]', 'chunk_id': 'A'}]
        answer, info = citations.finalize_answer('Nilai Rp1 [S1]', sources, rag.NO_CONTEXT)
        self.assertEqual(answer, 'Nilai Rp1 [S1]')
        self.assertFalse(info['abstained'])
        self.assertEqual(info['valid'], ['[S1]'])

        answer, info = citations.finalize_answer('Nilai Rp1', sources, rag.NO_CONTEXT)
        self.assertEqual(answer, rag.NO_CONTEXT)
        self.assertEqual(info['reason'], 'no_citation')

        answer, info = citations.finalize_answer('Nilai Rp1 [S9]', sources, rag.NO_CONTEXT)
        self.assertEqual(answer, rag.NO_CONTEXT)
        self.assertEqual(info['reason'], 'invalid_citation')

        answer, info = citations.finalize_answer('Nilai Rp1 [S1]', [], rag.NO_CONTEXT)
        self.assertEqual(answer, rag.NO_CONTEXT)
        self.assertEqual(info['reason'], 'no_context')

    def test_prompt_loader_and_context_block(self):
        prompt = prompting.load_system_prompt()
        self.assertEqual(prompt['version'], 'v1')
        self.assertEqual(len(prompt['sha256']), 64)
        system = prompting.render_system_prompt(prompt, 'TIDAK ADA')
        self.assertIn('TIDAK ADA', system)
        self.assertNotIn('{no_context}', system)
        context = prompting.context_block(
            '[S1]', {'chunk_id': 'A', 'doc_id': 'D', 'document_title': None}, 'Isi konteks.',
        )
        self.assertTrue(context.startswith('[S1]\nchunk_id: A'))
        self.assertNotIn('document_title', context)
        self.assertTrue(context.endswith('Isi konteks.'))

    def test_retrieval_mode_defaults_to_config(self):
        settings = {'retrieval': {'mode': 'keyword'}}
        mode, _ = rag.retrieval_settings(settings, SimpleNamespace())
        self.assertEqual(mode, 'keyword')
        with self.assertRaises(ValueError):
            rag.retrieval_settings(settings, SimpleNamespace(mode='tidak-ada'))


if __name__ == '__main__':
    unittest.main()
