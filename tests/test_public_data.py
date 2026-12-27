"""Independent targets for all public companions, including unresolved discrepancies."""

import csv
import json
import hashlib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "modules/public"


def rows(n):
    with (ROOT / f"results/tables/public{n:02}.tsv").open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


class PublicData(unittest.TestCase):
    def test_coverage_and_integrity(self):
        manifest = json.loads((PUBLIC / "sources.json").read_text())
        modules = set()
        for source in manifest.values():
            modules.update(source["modules"].split(","))
            if "file" in source:
                raw = (PUBLIC / "data" / source["file"]).read_bytes()
                self.assertEqual(hashlib.sha256(raw).hexdigest(), source["sha256"])
        self.assertEqual(modules, {f"{i:02}" for i in range(1, 15)})
        for i in range(1, 15):
            self.assertTrue(rows(i))
            self.assertTrue((ROOT / f"results/figures/public{i:02}.png").is_file())

    def test_foundations(self):
        self.assertEqual([int(r["day21"]) for r in rows(1)], [16, 10, 10, 9])
        self.assertEqual(
            [float(r["OJ_minus_VC"]) for r in rows(2)], [5.25, 5.93, -0.08]
        )
        self.assertEqual([int(r["inside"]) for r in rows(3)], [0, 21, 16])
        for field in ("exact_holm", "welch_holm"):
            self.assertEqual(
                [r["contrast"] for r in rows(4) if float(r[field]) < 0.05],
                ["trt2-trt1"],
            )

    def test_read_rounding_and_depth(self):
        self.assertEqual(
            [r["library"] for r in rows(5) if abs(float(r["residual_M"])) > 0.5],
            ["PBMC frozen 1"],
        )
        self.assertEqual([int(r["mean_of_medians"]) for r in rows(9)], [2062, 1627])

    def test_catalog_totals(self):
        for i, n, field in [
            (6, 125484020, "count"),
            (7, 173366, "count"),
            (14, 32986, "families"),
        ]:
            self.assertEqual(sum(int(r[field]) for r in rows(i)), n)
            self.assertEqual(int(rows(i)[0]["published_total"]), n)
        self.assertEqual(
            [round(float(r["percent"])) for r in rows(14)], [60, 5, 17, 18]
        )

    def test_drought_union_and_thresholds(self):
        self.assertEqual(
            [int(r["distinct_targets"]) for r in rows(8)],
            [4739, 5252, 9058, 9405, 12523, 5825, 5810, 9474, 9980, 13250],
        )
        self.assertEqual(
            [int(r["records"]) for r in rows(8) if r["day"] == "any"], [28454, 31089]
        )

    def test_soil_and_structure(self):
        self.assertEqual(
            [float(r["difference"]) for r in rows(10)], [-0.21, 0.64, -0.24]
        )
        self.assertEqual(
            {r["entry"]: float(r["angstrom"]) for r in rows(11)},
            {"1CRN": 1.5, "1EJG": 0.54, "3NIR": 0.48},
        )
        self.assertEqual(sum(int(r["sequences"]) for r in rows(12)), 334359)
        self.assertEqual(int(rows(12)[0]["text_total"]), 334356)
        self.assertEqual(int(rows(12)[0]["residual"]), 3)

    def test_seedling_groups(self):
        groups = rows(13)[:-2]
        self.assertEqual(len(groups), 20)
        self.assertEqual(sum(int(r["n"]) for r in groups), 181)
        self.assertEqual(sum(float(r["difference"]) > 0 for r in groups), 13)
