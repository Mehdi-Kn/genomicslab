"""Checks for the public case study, executed examples and course downloads."""
import csv
import json
import re
import subprocess
import unittest
import zipfile
from pathlib import Path

from test_foundation import ROOT, load

case = load("plant_case", "modules/04_biological_statistics/case.py")


def table(name):
    with (ROOT / f"results/tables/plant_{name}.tsv").open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


class StatisticsChapter(unittest.TestCase):
    def test_exact_count(self):
        self.assertEqual(case.exact([1, 2], [3, 4]), (2, 6))
        self.assertEqual(case.exact([1, 1], [1, 1]), (6, 6))
        with self.assertRaises(ValueError):
            case.exact([1], [1, 2])
        self.assertEqual([int(row["extreme"]) for row in table("exact")], [45806, 8930, 1592])

    def test_holm_monotone(self):
        self.assertEqual(case.holm([.6,.4,.5]),[1,1,1])
        self.assertEqual(case.holm([.08,.03,.04]),[.09,.09,.09])

    def test_implementations_agree_on_effects(self):
        for r,p in zip(table("welch"),table("exact"),strict=True):
            self.assertEqual(r["contrast"],p["contrast"])
            self.assertEqual(float(r["difference"]),float(p["difference"]))
            self.assertEqual(p["assignments"],"184756")
        for method in ["welch","exact"]:
            results = table(method)
            raw = [float(row["raw_p"]) for row in results]
            for r, adjusted in zip(results,case.holm(raw)):
                self.assertAlmostEqual(adjusted,float(r["holm_p"]),places=7)
        self.assertEqual([float(r["difference"]) for r in table("welch")],[-.371,.494,.865])

    def test_r_walkthrough(self):
        text=(ROOT / "website/stats-plants.qmd").read_text()
        examples=re.findall(r"^```r\n(.*?)^```",text,re.M|re.S)
        self.assertEqual(len(examples),2)
        run=subprocess.run(["Rscript","--vanilla","-"],input="\n".join(examples),
                           cwd=ROOT,text=True,capture_output=True,check=True)
        self.assertIn("0.047899",run.stdout)

    def test_download(self):
        with zipfile.ZipFile(ROOT / "results/statistics-figures.zip") as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(len(archive.namelist()),30)
            for i in range(1,16):
                self.assertTrue(archive.read(f"stats{i:02}.pdf").startswith(b"%PDF"))
                self.assertIn(b"<svg",archive.read(f"stats{i:02}.svg"))

    def test_library_data_for_interaction(self):
        script=(ROOT/"website/assets/course.html").read_text()
        with (ROOT/"datasets/synthetic/library_qc.tsv").open() as f:
            rows=list(csv.DictReader(f,delimiter="\t"))
        for name,key,factor in (("counts","total_reads",1000),("quality","q30_pct",1)):
            matrix=json.loads(re.search(r"const "+name+r" = (\[.*\]);",script)[1])
            self.assertEqual(matrix[0]+matrix[1],[float(r[key])/factor for r in rows])

    def test_reading_list(self):
        pages = "\n".join(p.read_text() for p in (ROOT/"website").rglob("*.qmd"))
        identifiers = set(re.findall(r"https://doi.org/([^)]+)",pages.lower()))
        bib=(ROOT/"website/assets/references.bib").read_text().lower()
        self.assertEqual(set(re.findall(r"doi = \{([^}]+)\}",bib)), identifiers)
