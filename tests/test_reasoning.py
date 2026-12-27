import json
import unittest
from modules.public import reasoning as labs


class ScientificReasoning(unittest.TestCase):
    def test_offline_payload(self):
        self.assertEqual(labs.render(), labs.DEST.read_text())
        curriculum = json.loads((labs.ROOT / 'curriculum.json').read_text())
        options = labs.comparisons()
        for item in curriculum:
            n = item['id']
            self.assertIn(f'data-reasoning="{n}"', (labs.ROOT / item['public']).read_text())
            self.assertGreaterEqual(len(set(options[n].values())), 2)

    def test_denominators(self):
        answers = labs.comparisons()
        for module, choice, expected in [
            ('01','Omit diet 1','29 of 30'),
            ('04','trt2-ctrl · Exact, Holm','above 0.05'),
            ('06','SNV','88.4965%'),
            ('08','Adjusted P below 0.01','15,931'),
            ('09','Reads in cells (%)','-15.65 percentage points'),
            ('12','Allow up to 3 sequences','Within tolerance'),
            ('13','At least 6 seedlings','13 of 20'),
            ('14','All except private','6,070 excluded')]:
            self.assertIn(expected, answers[module][choice])
