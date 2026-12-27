#!/usr/bin/env python3
"""Validate input, compute a deterministic QC report, plot individual samples."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[2]

def read_libraries(path):
    with Path(path).open(newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    seen = set()
    for row in rows:
        row["total_reads"] = int(row["total_reads"])
        row["q30_pct"] = float(row["q30_pct"])
        if row["sample_id"] in seen or not row["sample_id"]:
            raise ValueError("Sample IDs must be unique and nonempty")
        if row["group"] not in {"control", "treated"}:
            raise ValueError("Unexpected sample group")
        if row["total_reads"] < 0 or not 0 <= row["q30_pct"] <= 100:
            raise ValueError("Impossible QC metric")
        seen.add(row["sample_id"])
    return rows

def assess(row, min_reads=1_000_000, min_q30=90):
    return "PASS" if row["total_reads"] >= min_reads and row["q30_pct"] >= min_q30 else "REVIEW"

def main():
    rows = read_libraries(ROOT / "datasets/synthetic/library_qc.tsv")
    tables = ROOT / "results/tables"
    figures = ROOT / "results/figures"
    tables.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)
    for row in rows:
        row["qc_status"] = assess(row)
    with (tables / "python_qc.tsv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    fig, ax = plt.subplots(figsize=(9, 4.8), layout="constrained")
    colors = ["#168a83" if r["qc_status"] == "PASS" else "#c26032" for r in rows]
    ax.bar([r["sample_id"] for r in rows], [r["total_reads"]/1e6 for r in rows], color=colors)
    ax.axhline(1.0, color="#364b59", linestyle="--", linewidth=1.2, label="Read threshold")
    ax.set(title="Simulated library yield by sample", ylabel="Total reads (millions)", xlabel="Fictional sample ID")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(handles=[Patch(color="#168a83", label="PASS"), Patch(color="#c26032", label="REVIEW"),
                       Line2D([0],[0], color="#364b59", linestyle="--", label="Read threshold")],
              frameon=False, loc="upper center", bbox_to_anchor=(0.5,-0.17), ncol=3)
    fig.savefig(figures / "python_qc.png", dpi=165, facecolor="white")
    plt.close(fig)
    print(f"QC: {sum(r['qc_status']=='PASS' for r in rows)} passed of {len(rows)}")

if __name__ == "__main__":
    main()
