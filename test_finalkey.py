import json, pathlib, unittest
from finalkey import answer, load_data

ROOT = pathlib.Path(__file__).parent

class FinalKeyTests(unittest.TestCase):
    def test_answer_parser(self):
        self.assertEqual(answer('A'), 'A')
        self.assertEqual(answer('The answer is C'), 'C')
        self.assertEqual(answer('answer: d'), 'D')
        self.assertIsNone(answer('I do not know'))
        self.assertIsNone(answer('AB'))

    def test_public_dataset(self):
        data = load_data(ROOT / 'data/kpsc-paired-sample.json')
        self.assertEqual(len(data['key']), 223)
        self.assertEqual(data['metadata']['schema'], 'finalkey.paired-objective.v1')

    def test_retained_response_counts(self):
        for name in ('qwen2.5-3b-responses.jsonl', 'qwen3.8-max-responses.jsonl'):
            rows = [json.loads(x) for x in (ROOT / 'results' / name).read_text().splitlines() if x]
            self.assertEqual(len(rows), 446)

if __name__ == '__main__':
    unittest.main()
