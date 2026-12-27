#!/usr/bin/env python3
"""Exact two-sided randomization test of a difference in means."""
import csv
import itertools
from pathlib import Path
from statistics import mean
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]

def exact_test(values, treated, n_treated):
    """Enumerate assignments of n_treated labels; assumes exchangeability."""
    treated = set(treated)
    def difference(idx):
        idx = set(idx)
        return mean(v for i,v in enumerate(values) if i in idx) - mean(v for i,v in enumerate(values) if i not in idx)
    observed = difference(treated)
    null = [difference(idx) for idx in itertools.combinations(range(len(values)), n_treated)]
    p = sum(abs(d) >= abs(observed) - 1e-9 for d in null) / len(null)
    return observed, p, null

def main():
    with (ROOT / "datasets/synthetic/library_qc.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    values = [int(r["total_reads"]) for r in rows]
    treated = [i for i,r in enumerate(rows) if r["group"] == "treated"]
    observed, p, null = exact_test(values, treated, len(treated))
    tables = ROOT / "results/tables"
    figures = ROOT / "results/figures"
    tables.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)
    with (tables / "permutation_test.tsv").open("w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["statistic", "observed_reads", "exact_two_sided_p", "assignments", "data_origin"])
        w.writerow(["mean_treated_minus_control", f"{observed:.6f}", f"{p:.9f}", len(null), "synthetic"])
    fig, ax = plt.subplots(figsize=(8.5, 4.7), layout="constrained")
    ax.hist([x/1e6 for x in null], bins=24, color="#a2c8c0", edgecolor="white")
    ax.axvline(observed/1e6, color="#a9432d", lw=2, label="Observed difference")
    ax.axvline(-observed/1e6, color="#a9432d", lw=1.5, linestyle="--", label="Opposite tail")
    ax.set(title="Exact label-permutation distribution", xlabel="Treated − control mean reads (millions)", ylabel="Label assignments")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5,-0.18), ncol=2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(figures / "permutation_distribution.png", dpi=165, facecolor="white")
    plt.close(fig)
    print(f"Observed difference={observed:,.0f} reads; exact p={p:.6g}; assignments={len(null)}")

if __name__ == "__main__":
    main()
