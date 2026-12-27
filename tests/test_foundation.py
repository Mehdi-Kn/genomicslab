import csv
import importlib.util
import math
from statistics import mean, median
from pathlib import Path
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]

def load(name, relative):
    spec=importlib.util.spec_from_file_location(name, ROOT/relative)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

qc=load("qc", "modules/03_python_for_biology/run.py")
stats=load("stats", "modules/04_biological_statistics/run.py")

def read_report(name):
    with (ROOT/"results/tables"/name).open() as f:
        return {r["sample_id"]:r["qc_status"] for r in csv.DictReader(f, delimiter="\t")}

class Foundation(unittest.TestCase):
    def test_qc_boundary(self):
        self.assertEqual(qc.assess({"total_reads":1_000_000, "q30_pct":90}), "PASS")
        self.assertEqual(qc.assess({"total_reads":999_999, "q30_pct":100}), "REVIEW")
        self.assertEqual(qc.assess({"total_reads":1_000_000, "q30_pct":89.9}), "REVIEW")
    def test_invalid_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"bad.tsv"
            p.write_text("sample_id\tgroup\ttotal_reads\tq30_pct\nS1\tcontrol\t1000\t101\n")
            with self.assertRaises(ValueError):
                qc.read_libraries(p)
    def test_duplicate_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"bad.tsv"
            p.write_text("sample_id\tgroup\ttotal_reads\tq30_pct\nS1\tcontrol\t1000\t91\nS1\tcontrol\t1000\t92\n")
            with self.assertRaises(ValueError):
                qc.read_libraries(p)
    def test_reports_agree(self):
        shell=read_report("linux_qc.tsv")
        python=read_report("python_qc.tsv")
        self.assertEqual(shell, python)
        self.assertEqual(len(shell), 12)
        self.assertEqual({k for k,v in shell.items() if v=="REVIEW"}, {"C02","C05"})
    def test_exact_permutation(self):
        d,p,null=stats.exact_test([1,2,3,4], [2,3], 2)
        self.assertEqual(d, 2)
        self.assertEqual(len(null), math.comb(4,2))
        self.assertAlmostEqual(p, 2/6)
    def test_equal_groups(self):
        d,p,null=stats.exact_test([7]*6,[3,4,5],3)
        self.assertEqual(d,0)
        self.assertEqual(p,1)
    def test_r_group_summary(self):
        rows=qc.read_libraries(ROOT/"datasets/synthetic/library_qc.tsv")
        with (ROOT/"results/tables/r_group_summary.tsv").open() as f:
            observed={r["group"]:r for r in csv.DictReader(f, delimiter="\t")}
        for group in ("control","treated"):
            values=[r["total_reads"] for r in rows if r["group"]==group]
            self.assertEqual(int(observed[group]["n"]),len(values))
            self.assertAlmostEqual(float(observed[group]["mean_reads"]),mean(values),places=6)
            self.assertEqual(float(observed[group]["median_reads"]),median(values))
    def test_teaching_result(self):
        with (ROOT/"results/tables/permutation_test.tsv").open() as f:
            result=next(csv.DictReader(f, delimiter="\t"))
        self.assertEqual(result["assignments"],"924")
        self.assertAlmostEqual(float(result["observed_reads"]),418333.333333,places=5)
        self.assertAlmostEqual(float(result["exact_two_sided_p"]),2/924,places=8)

if __name__ == "__main__":
    unittest.main()
