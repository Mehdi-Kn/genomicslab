"""Validate course commands, quantitative examples and data behind the diagrams."""
import csv
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results/tables"
spec = importlib.util.spec_from_file_location("advanced", ROOT / "modules/advanced/run.py")
advanced = importlib.util.module_from_spec(spec)
spec.loader.exec_module(advanced)


def read(name):
    with (TABLES / f"{name}.tsv").open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


class Advanced(unittest.TestCase):
    def test_walkthroughs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for module in ["advanced", "genomics"]:
                shutil.copytree(ROOT / "modules" / module, root / "modules" / module)
            for i in range(8, 15):
                page = next((ROOT / "website/modules").glob(f"{i:02}-*.qmd"))
                blocks = re.findall(r"^```bash\n(.*?)^```", page.read_text(), re.M | re.S)
                self.assertTrue(blocks)
                subprocess.run(["bash", "-eu", "-o", "pipefail"], input="\n".join(blocks),
                               text=True, cwd=root, check=True, capture_output=True)
            output = list((root / "results/tables").glob("*.tsv"))
            self.assertEqual(len(output), 9)
            for path in output:
                self.assertEqual(path.read_bytes(), (TABLES / path.name).read_bytes())

    def test_rna(self):
        self.assertEqual([float(r["cpm"]) for r in read("rna")],
                         [2000, 3000, 4000, 6000, 10000, 15000, 10000, 15000])

    def test_weighting(self):
        rows = read("cells")
        for group, pooled, average in [("A", 26, 50), ("B", 55, 35)]:
            subset = [r for r in rows if r["donor"].startswith(group)]
            self.assertEqual(sum(int(r["cells"]) for r in subset), 100)
            self.assertEqual(sum(int(r["positive"]) for r in subset), pooled)
            self.assertEqual(sum(float(r["percent"]) for r in subset) / 2, average)

    def test_composition(self):
        rows = read("community")
        self.assertEqual([float(r["shannon_nats"]) for r in rows], [1.05492, .950271, .950271])
        self.assertEqual([int(r["total"]) for r in rows], [100, 200, 100])

    def test_points(self):
        distances = [float(r["displacement_A"]) for r in read("structure")]
        self.assertEqual(distances, [0, 1, 1, 0, 3, 6])
        self.assertEqual(sum(v*v for v in distances), 47)

    def test_workflow(self):
        self.assertEqual([int(r["finish"]) for r in read("schedule")], [15, 9, 8])
        for durations, workers in [([6], 0), ([1, -2], 1)]:
            with self.assertRaises(ValueError):
                advanced.schedule(durations, workers)
        for r in read("audit"):
            digest = hashlib.sha256((TABLES / (r["artifact"]+".tsv")).read_bytes()).hexdigest()
            self.assertEqual(r["first_sha256"], digest)
            self.assertEqual(r["second_sha256"], digest)

    def test_genotypes(self):
        rows = read("population")
        self.assertEqual([float(r["freq_Y"]) for r in rows], [.2, .8, .5, .5, 0, 1])
        self.assertEqual([float(r["observed_H"]) for r in rows], [.4, .4, .5, 1, 0, 0])
        self.assertEqual([float(r["expected_H"]) for r in rows], [.32, .32, .5, .5, 0, 0])

    def test_bootstrap_by_dynamic_programming(self):
        from collections import Counter
        counts = Counter({(0, 0, 0): 1})
        patterns = [r["pattern"] for r in read("patterns")]
        labels = ["AB|CD", "AC|BD", "AD|BC"]
        for _ in patterns:
            updated = Counter()
            for votes, multiplicity in counts.items():
                for pattern in patterns:
                    updated[tuple(v+(pattern == label) for v, label in zip(votes, labels))] += multiplicity
            counts = updated
        self.assertEqual(sum(counts.values()), 8**8)
        totals = Counter()
        for votes, count in counts.items():
            winners = [label for v, label in zip(votes, labels) if v == max(votes)]
            totals[winners[0] if len(winners) == 1 else "tie"] += count
        self.assertEqual(totals, {r["outcome"]: int(r["draws"]) for r in read("support")})

    def test_illustrated_lessons(self):
        for item in json.loads((ROOT / "curriculum.json").read_text()):
            page = ROOT / f"website/modules/{item['id']}-{item['slug']}.qmd"
            source = page.read_text()
            self.assertIn("https://doi.org/", source)
            for kind in (["lesson", "concept"] if int(item["id"]) >= 8 else ["lesson"]):
                name = f"{kind}{item['id']}.png"
                self.assertIn(name, source)
                self.assertEqual((ROOT / "results/figures" / name).read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
