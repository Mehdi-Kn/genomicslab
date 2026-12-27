"""Check the public tutorial commands and the generated teaching tables."""
import csv
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Genomics(unittest.TestCase):
    def test_examples(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "modules/genomics", root / "modules/genomics")
            for number in ("05", "06", "07"):
                page = next((ROOT / "website/modules").glob(f"{number}-*.qmd"))
                blocks = re.findall(r"^```bash\n(.*?)^```", page.read_text(), re.M | re.S)
                self.assertTrue(blocks)
                subprocess.run(["bash", "-eu", "-o", "pipefail"], input="\n".join(blocks),
                               cwd=root, text=True, check=True, capture_output=True)
            for name in ("coverage", "site_evidence", "events", "benchmark"):
                path = Path("results/tables") / f"{name}.tsv"
                self.assertEqual((root / path).read_text(), (ROOT / path).read_text())

    def rows(self, name):
        with (ROOT / f"results/tables/{name}.tsv").open() as stream:
            return list(csv.DictReader(stream, delimiter="\t"))

    def test_coverage(self):
        rows = self.rows("coverage")
        self.assertEqual([int(r["clear"]) for r in rows], [4, 3, 0, 0, 2, 3])
        self.assertEqual([int(r["all_observations"]) for r in rows], [4, 4, 4, 0, 2, 4])

    def test_sites(self):
        rows = self.rows("site_evidence")
        self.assertEqual([r["alt_fraction"] for r in rows], ["0.200", "0.500", "NA", "0.500"])
        self.assertEqual([r["position"] for r in rows if r["feature"] == "region_A"], ["2", "3"])
        self.assertEqual([int(r["depth"]) for r in rows], [10, 2, 0, 10])

    def test_event_accounting(self):
        events = self.rows("events")
        self.assertEqual(len({r["event"] for r in events}), len(events))
        report = self.rows("benchmark")
        self.assertEqual([(r["precision"], r["recall"]) for r in report],
                         [("1.000", "0.500"), ("0.500", "1.000"),
                          ("0.500", "1.000"), ("NA", "0.000")])
        self.assertEqual([sum(int(r[key]) for r in report) for key in ("TP", "FP", "FN")],
                         [3, 2, 3])
