import unittest

from src import benchmark


class BenchmarkParserTests(unittest.TestCase):
    def test_extract_regulation_formats(self):
        self.assertEqual(
            benchmark.extract_regulation('PP No. 55 Tahun 2022 Pasal 56 ayat (1) dan (2)'),
            ('PP', '55', '2022'),
        )
        self.assertEqual(
            benchmark.extract_regulation('PER-17/PJ/2015 Pasal 2'),
            ('DJP', '17', '2015'),
        )
        self.assertEqual(
            benchmark.extract_regulation('Kepgub DIY No. 443 Tahun 2025'),
            ('KEPGUB', '443', '2025'),
        )
        self.assertEqual(
            benchmark.extract_regulation('PerBPOM No. 4 Tahun 2024'),
            ('BPOM', '4', '2024'),
        )
        self.assertEqual(
            benchmark.extract_regulation('Kepkaban BPJPH No. 78 Tahun 2023'),
            ('BPJPH', '78', '2023'),
        )

    def test_extract_locators(self):
        locators = benchmark.extract_locators(
            'PP No. 55 Tahun 2022 Pasal 56 ayat (1) dan (2)'
        )
        self.assertEqual(locators['pasal'], ['56'])
        self.assertEqual(locators['ayat'], ['1', '2'])

        locators = benchmark.extract_locators('Pasal 60 ayat (2), (3), dan (5)')
        self.assertEqual(locators['pasal'], ['60'])
        self.assertEqual(locators['ayat'], ['2', '3', '5'])

        locators = benchmark.extract_locators(
            'Kepgub DIY No. 443 Tahun 2025 Lampiran Tabel No. 1'
        )
        self.assertTrue(locators['lampiran'])

    def test_parse_relevant_final_carries_regulation(self):
        segments = benchmark.parse_relevant_final(
            'PP No. 55 Tahun 2022 Pasal 56 ayat (1) dan (2); Pasal 60 ayat (2)'
        )
        self.assertEqual(len(segments), 2)
        self.assertEqual(segments[1]['reg'], ('PP', '55', '2022'))
        self.assertEqual(segments[1]['locators']['pasal'], ['60'])

    def test_agreement_label(self):
        self.assertEqual(benchmark.agreement_label('1', '1'), 'both1')
        self.assertEqual(benchmark.agreement_label('0', '0'), 'both0')
        self.assertEqual(benchmark.agreement_label('1', '0'), 'disagree')
        self.assertEqual(benchmark.agreement_label('', ''), 'blank')

    def test_parse_sources(self):
        self.assertEqual(
            benchmark.parse_sources('DOC-011, DOC-289'),
            ['DOC-011', 'DOC-289'],
        )
        self.assertEqual(benchmark.parse_sources('-'), [])
        self.assertEqual(benchmark.parse_sources(''), [])


class BenchmarkDatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records, cls.report = benchmark.build_dataset(benchmark.DEFAULT_CSV)
        cls.by_id = {record['id']: record for record in cls.records}

    def test_dataset_shape(self):
        self.assertEqual(len(self.records), 100)
        self.assertEqual(self.report['total'], 100)
        self.assertEqual(
            sum(1 for record in self.records if record['gold_level'] == 'out_of_corpus'),
            18,
        )
        self.assertEqual(self.report['gold_level']['out_of_corpus'], 18)

    def test_q001_maps_pasal_chunks(self):
        record = self.by_id['Q001']
        self.assertEqual(record['gold_level'], 'chunk')
        self.assertIn('DOC-011_C0063', record['gold_chunks'])

    def test_q035_maps_to_pasal_8(self):
        record = self.by_id['Q035']
        self.assertEqual(record['gold_level'], 'chunk')
        self.assertTrue(record['gold_chunks'])
        self.assertTrue(all(chunk.startswith('DOC-089') for chunk in record['gold_chunks']))

    def test_q021_ignores_expected_source_ids_and_maps_from_relevant_final(self):
        record = self.by_id['Q021']
        self.assertNotIn('expected_source_ids', record)
        self.assertEqual(record['gold_quality'], 'ok')
        self.assertNotIn('DOC-333', record['gold_docs'])
        self.assertIn('DOC-201', record['gold_docs'])
        self.assertTrue(any(c.startswith('DOC-201_') for c in record['gold_chunks']))

    def test_q030_disambiguates_omnibus_pasal_and_excludes_cukup_jelas(self):
        record = self.by_id['Q030']
        self.assertIn('DOC-021_C0819', record['gold_chunks'])
        self.assertNotIn('DOC-021_C0706', record['gold_chunks'])

    def test_all_gold_chunks_exist_in_corpus_and_qrels_aligned(self):
        corpus_chunks = {
            c['chunk_id']: c
            for group in benchmark.load_chunks().values()
            for c in group
        }
        for record in self.records:
            for chunk_id in record['gold_chunks']:
                self.assertIn(chunk_id, corpus_chunks)
                self.assertFalse(benchmark._is_trivial_penjelasan(corpus_chunks[chunk_id]))
        qrels = benchmark.build_qrels(self.records, corpus_chunks)
        covered = {entry['instance_id'] for entry in qrels}
        self.assertEqual(len(covered), 100)

    def test_out_of_corpus_rows_have_no_gold_docs(self):
        for record in self.records:
            if record['gold_level'] == 'out_of_corpus':
                self.assertEqual(record['gold_docs'], [])
                self.assertEqual(record['gold_chunks'], [])


if __name__ == '__main__':
    unittest.main()
