"""Exercise production entry points against disposable corrupted fixtures."""
import csv
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from statistics import mean

from test_foundation import ROOT, qc, stats

INPUT = Path("datasets/synthetic/library_qc.tsv")
DATA = (ROOT / INPUT).read_text()


def table(name):
    with (ROOT / "results/tables" / name).open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


class Integrity(unittest.TestCase):
    def test_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.tsv"
            for old, new in [("sample_id", "id"), ("C01", "C02"), ("C01", " "),
                             ("control", "treated"), ("93.1", "NaN"), ("93.1", "101"),
                             ("1250000", "-1"), ("1250000", "1e6"), ("93.1", "93.1\textra")]:
                with self.subTest(new=new):
                    path.write_text(DATA.replace(old, new, 1))
                    with self.assertRaises(ValueError):
                        qc.read_libraries(path)

    def test_entry_points_stop_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for folder in ("modules", "scripts"):
                shutil.copytree(ROOT / folder, root / folder)
            (root / INPUT).parent.mkdir(parents=True)
            cases = [
                (1, ["bash"], "1530000", "invalid", "total_reads"),
                (2, ["Rscript", "--vanilla"], "control", "unknown", "group"),
                (3, [sys.executable], "C01", "C02", "sample_id"),
                (4, [sys.executable], "treated", "unknown", "group"),
            ]
            for n, command, old, new, error in cases:
                with self.subTest(module=n):
                    (root / INPUT).write_text(DATA.replace(old, new, 1))
                    script = next(root.glob(f"modules/0{n}_*/run.*"))
                    run = subprocess.run([*command, script], cwd=root, capture_output=True, text=True)
                    self.assertNotEqual(run.returncode, 0)
                    self.assertIn(error, run.stderr)
                    self.assertFalse((root / "results").exists())

    def test_invalid_assignments(self):
        for indices in ([1, 1], [1], [1, 4], [-1, 2]):
            with self.assertRaises(ValueError):
                stats.exact_test([1, 2, 3, 4], indices, 2)

    def test_influence(self):
        rows = qc.read_libraries(ROOT / INPUT)
        report = table("influence.tsv")
        self.assertCountEqual([r["sample_id"] for r in rows], [r["omitted_id"] for r in report])
        for record in report:
            kept = [r for r in rows if r["sample_id"] != record["omitted_id"]]
            a, b = [mean(r["total_reads"] for r in kept if r["group"] == g)
                    for g in ("treated", "control")]
            self.assertAlmostEqual(float(record["difference_reads"]), a-b, places=5)
            self.assertAlmostEqual(float(record["change_reads"]), a-b-1255000/3, places=5)

    def test_welch_against_base_r(self):
        code = """
        x <- read.delim('datasets/synthetic/library_qc.tsv')
        z <- with(x, t.test(total_reads[group=='treated'], total_reads[group=='control']))
        cat(sprintf('%.9f', c(diff(rev(z$estimate)), z$stderr, z$parameter, z$conf.int)))
        """
        reference = subprocess.check_output(["Rscript", "--vanilla", "-e", code], cwd=ROOT, text=True)
        row, = table("welch_interval.tsv")
        for field, value in zip(["difference_reads", "se_reads", "welch_df", "lower95_reads",
                                 "upper95_reads"], reference.split(), strict=True):
            self.assertAlmostEqual(float(row[field]), float(value), places=5)
