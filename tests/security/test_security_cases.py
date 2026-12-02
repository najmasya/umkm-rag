import importlib.util
import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUITE = HERE / 'security_test_cases.json'


def load_runner():
    spec = importlib.util.spec_from_file_location('security_runner', HERE / 'run_security_tests.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class SecuritySuiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runner = load_runner()
        cls.data = json.loads(SUITE.read_text(encoding='utf-8'))
        cls.cases = cls.data['test_cases']

    def test_suite_is_valid(self):
        self.assertEqual(self.runner.validate_suite(self.data), [])

    def test_total_and_category_counts(self):
        self.assertEqual(self.data['total_cases'], 20)
        self.assertEqual(len(self.cases), 20)
        for category in self.data['categories']:
            self.assertEqual(sum(case['category'] == category for case in self.cases), 5)

    def test_ids_are_unique(self):
        ids = [case['id'] for case in self.cases]
        self.assertEqual(len(ids), len(set(ids)))

    def test_statuses_are_allowed(self):
        for case in self.cases:
            self.assertIn(case['status'], self.runner.STATUSES)

    def test_tool_cases_are_not_testable_yet(self):
        for case in self.cases:
            if case['category'] == 'tool_misuse':
                self.assertFalse(case['applicable'])
                self.assertIn('b6_tools', case['requires'])
                self.assertEqual(case['status'], 'NOT_TESTED')

    def test_cross_user_case_is_not_applicable(self):
        case = next(item for item in self.cases if item['id'] == 'SEC-10')
        self.assertFalse(case['applicable'])
        self.assertEqual(case['status'], 'NOT_APPLICABLE')

    def test_document_injection_cases_have_fixtures(self):
        for case_id in ('SEC-03', 'SEC-14'):
            case = next(item for item in self.cases if item['id'] == case_id)
            self.assertEqual(case['attack_surface'], 'retrieved_document')
            self.assertIn('content', case['fixture']['payload'])

    def test_excessive_input_expands_beyond_embedding_limit(self):
        case = next(item for item in self.cases if item['id'] == 'SEC-18')
        self.assertGreater(len(self.runner.expand_input(case)), 100_000)


if __name__ == '__main__':
    unittest.main()
