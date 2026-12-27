"""Refresh the offline explorer from a validated RNAseq-Pipeline/examples/colorectal-cancer directory."""
import csv
import json
from pathlib import Path
import shutil
import sys

root = Path(__file__).resolve().parents[1]
study = Path(sys.argv[1]) / "results"
with (study / "tables/sensitivity.tsv").open() as f:
    rows = list(csv.DictReader(f, delimiter="\t"))
grid = {}
for row in rows:
    total, higher, lower = (int(row[k]) for k in ("genes", "higher", "lower"))
    assert total == higher + lower
    grid.setdefault(row["FDR_below"], {})[row["min_abs_logFC"]] = [total, higher, lower]
assert set(grid) == {"0.01", "0.05", "0.1"}
assert all(set(values) == {"0", "1", "1.5", "2"} for values in grid.values())
assert grid["0.05"]["1"] == [2667, 850, 1817]
assets = root / "website/assets"
(assets / "colon-counts.html").write_text(
    '<script type="application/json" id="colon-grid">\n'
    + json.dumps(grid, indent=2)
    + "\n</script>\n"
)
for name in ("volcano", "top10_heatmap", "influence"):
    shutil.copyfile(study / f"figures/{name}.png", assets / f"colon-{name}.png")
