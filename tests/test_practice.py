"""Independent arithmetic and end-to-end checks for the course practice studio."""
import csv
import importlib.util
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results/tables"
SCRIPT = ROOT / "modules/practice/run.py"
spec = importlib.util.spec_from_file_location("practice",SCRIPT)
practice = importlib.util.module_from_spec(spec)
spec.loader.exec_module(practice)


def results(code):
    with (TABLES/f"practice{code}.tsv").open() as stream:
        return [(label, float(x) if x!="NA" else None, float(y))
                for label,x,y in list(csv.reader(stream,delimiter="\t"))[1:]]


class Practice(unittest.TestCase):
    def test_rebuild_without_prior_exercise_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / SCRIPT.relative_to(ROOT)
            source.parent.mkdir(parents=True)
            shutil.copyfile(SCRIPT,source)
            tables = root / "results/tables"
            shutil.copytree(TABLES, tables, ignore=shutil.ignore_patterns("practice*"))
            subprocess.run([sys.executable,source,"all"],cwd=root,check=True,capture_output=True)
            self.assertEqual(len(list(tables.glob("practice*.tsv"))),13)
            for path in tables.glob("practice*.tsv"):
                self.assertEqual(path.read_bytes(), (TABLES/path.name).read_bytes())

    def test_published_answers_match_calculations(self):
        expected = {
            "01":5070/6920*100, "02":203.437132,"03":3,
            "04":math.ceil(2*(1.96*1.5)**2),"05":100*(4-1)/6, "06":500/11,
            "07":(50+100+100+0)/4,"08":80e6/30000,"09":(80+20)/2-60,
            "10":100/3,"11":math.hypot(4,3),"12":3*8-15,"13":.6**2/2,"14":400/7,
        }
        for item in json.loads((ROOT/"curriculum.json").read_text()):
            source = (ROOT/item["practice"]).read_text()
            code, value = re.findall(r'data-practice="(\d+)" data-answer="([-\d.]+)"',source)[0]
            self.assertEqual(code, item["id"])
            digits = len(value.partition(".")[2])
            self.assertEqual(float(value),round(expected[code],digits))
            if code!="04":
                self.assertIn(f"python modules/practice/run.py {code}",source)

    def test_qc_checks(self):
        self.assertAlmostEqual(results("01")[0][2],100*507/692,places=5)
        for label,a,b in results("02"):
            self.assertAlmostEqual(b/a,math.sqrt(6/5),places=6)
        self.assertEqual([(x,y) for _,x,y in results("03")], [(0,1),(0,1),(1,1),(0,1)])

    def test_evidence_checks(self):
        rows=results("05")
        for col in (1,2):
            series=[r[col] for r in rows]
            self.assertEqual(series,sorted(series,reverse=True))
        self.assertTrue(all(x>=y for _,x,y in rows))
        self.assertEqual(results("06")[2],("Site 3",None,0))
        self.assertAlmostEqual(results("06")[3][2],500/11,places=5)
        self.assertEqual(results("07")[-1],("Both",50,62.5))

    def test_weighting_checks(self):
        self.assertEqual(results("08")[1],("bulk B",5000,5200))
        self.assertEqual([label for label,x,y in results("09") if x<y],["Omit A1","Omit B2"])
        self.assertEqual(results("10")[-1][2],0)
        self.assertAlmostEqual(results("10")[-1][1],100/3,places=5)

    def test_structural_and_advanced_checks(self):
        self.assertAlmostEqual(results("11")[-1][2],math.sqrt(180),places=5)
        self.assertEqual([x+y for _,x,y in results("12")],[15,18,24])
        for row,(p,q) in zip(results("13"),[(.2,.8),(.5,.5),(0,1)],strict=True):
            self.assertAlmostEqual(row[2]-row[1],(p-q)**2/2)
        self.assertEqual(results("14")[0][2],results("14")[-1][1])

    def test_invalid_inputs(self):
        for function,rows in [
            (practice.plus_one,[dict(depth=2,alt_count=3)]),
            (practice.recall,[{"class":"DEL","TP":0,"FN":0}]),
            (practice.timing,[dict(workers=1,finish=1)]),
            (practice.diversity,[dict(locus="example",freq_Y=-.01)]),
            (practice.votes,[dict(pattern="constant")])]:
            with self.subTest(function=function.__name__),patch.object(practice,"read",return_value=rows):
                with self.assertRaises(ValueError):
                    list(function())

    def test_editable_plots(self):
        with zipfile.ZipFile(ROOT/"results/practice-figures.zip") as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()),26)
            for number in practice.LABS:
                self.assertIn(b"<svg",z.read(f"practice{number}.svg"))
                self.assertTrue(z.read(f"practice{number}.pdf").startswith(b"%PDF"))
