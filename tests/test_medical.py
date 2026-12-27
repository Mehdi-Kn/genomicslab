"""The offline controls must agree with the validated RNA analysis."""
import json
from pathlib import Path
import unittest


class ColonStudy(unittest.TestCase):
    def test_thresholds(self):
        html = (Path(__file__).resolve().parents[1] /
                "website/assets/colon-counts.html").read_text()
        grid = json.loads(html.split(">", 1)[1].split("<")[0])
        self.assertEqual(grid["0.05"]["1"], [2667, 850, 1817])
        self.assertEqual(grid["0.05"]["2"], [646, 169, 477])
        self.assertEqual(len(grid), 3)
        for q in ("0.01", "0.05", "0.1"):
            previous = 19174
            for effect in ("0", "1", "1.5", "2"):
                total, higher, lower = grid[q][effect]
                self.assertEqual(total, higher + lower)
                self.assertLessEqual(total, previous)
                previous = total
