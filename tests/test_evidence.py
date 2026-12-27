"""Check scope, statistical boundaries and consistency with the offline reader."""

import csv
import json
import unittest
from pathlib import Path
from modules.public import sensitivity as study

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "modules/public"


class Evidence(unittest.TestCase):
    def test_scope_and_sources(self):
        with (PUBLIC / "evidence.tsv").open() as f:
            register = list(csv.DictReader(f, delimiter="\t"))
        manifest = json.loads((PUBLIC / "sources.json").read_text())
        guide = (ROOT / "website/evidence.qmd").read_text()
        curriculum = json.loads((ROOT / "curriculum.json").read_text())
        for r, item in zip(register, curriculum, strict=True):
            n = item["id"]
            self.assertEqual(n, r["module"])
            self.assertEqual(
                r["primary_analysis"],
                "Reproduction" if n in {"06", "07", "08", "14"} else "Reanalysis",
            )
            self.assertEqual(
                set(r["source_keys"].split(",")),
                {k for k, v in manifest.items() if n in v["modules"].split(",")},
            )
            self.assertTrue((ROOT / r["result_file"]).is_file())
            self.assertIn(
                "**" + r["primary_analysis"] + "**", (ROOT / item["public"]).read_text()
            )
            for key in ("checked", "unverified", "input"):
                self.assertIn(r[key], guide)

    def test_boundaries(self):
        values = [("a", 0.01, 1), ("b", 0.009, -1), ("b", 0.009, 1), ("c", 0, 0.99)]
        self.assertEqual(study.summarize(values, 0.01, 1)["genes"], 1)
        self.assertEqual(study.summarize(values, 0.01, 1)["both_signs"], 1)

    def test_reject_bad_inputs(self):
        r = dict(target_id="1", day="6", adjusted_p=".01", log2fc="1")
        for records in (
            [r, r],
            [dict(r, day="5")],
            [dict(r, adjusted_p="nan")],
            [dict(r, log2fc="inf")],
        ):
            with self.assertRaises(ValueError):
                list(study.parse(records))

    def test_grid_and_reader(self):
        rows = study.grid()
        self.assertEqual(len(rows), 20)
        self.assertEqual(
            (ROOT / "website/assets/drought-counts.html").read_text(), study.embed(rows)
        )
        with study.TABLE.open() as f:
            self.assertEqual(
                list(csv.DictReader(f, delimiter="\t")),
                [{k: str(v) for k, v in r.items()} for r in rows],
            )
        for r in rows:
            self.assertEqual(r["one_day"] + r["repeated"], r["genes"])
            self.assertLessEqual(r["both_signs"], r["repeated"])
            for other in rows:
                if (
                    other["p_below"] >= r["p_below"]
                    and other["min_abs_log2fc"] <= r["min_abs_log2fc"]
                ):
                    self.assertGreaterEqual(other["genes"], r["genes"])
        ref = next(r for r in rows if r["p_below"] == 0.01 and r["min_abs_log2fc"] == 1)
        self.assertEqual(
            (ref["genes"], ref["repeated"], ref["both_signs"]), (12523, 8970, 489)
        )
