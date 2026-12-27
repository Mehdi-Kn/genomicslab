#!/usr/bin/env python3
"""Exact two-sided randomization test of a difference in means."""
import csv
import sys
import itertools
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(ROOT / "scripts"))
from validate_qc import INPUT, read_libraries


def exact_test(values, treated, n_treated):
    """Compare integer numerators so ties need no floating-point tolerance."""
    n = len(values)
    indices = set(treated)
    if (not 0 < n_treated < n or len(indices) != n_treated
            or len(treated) != n_treated or not indices <= set(range(n))):
        raise ValueError("Invalid treated indices or group size")
    total = sum(values)
    denominator = n_treated * (n - n_treated)

    def score(group):
        return n * sum(values[i] for i in group) - n_treated * total

    observed = score(indices)
    scores = [score(group) for group in itertools.combinations(range(n), n_treated)]
    extreme = sum(abs(s) >= abs(observed) for s in scores)
    return observed / denominator, extreme / len(scores), [s / denominator for s in scores]


def main():
    rows = read_libraries(INPUT)
    values = [r["total_reads"] for r in rows]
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
    with (tables / "influence.tsv").open("w", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(["omitted_id", "difference_reads", "change_reads"])
        for i, row in enumerate(rows):
            kept = rows[:i] + rows[i+1:]
            def average(label):
                counts = [r["total_reads"] for r in kept if r["group"] == label]
                return sum(counts) / len(counts)
            delta = average("treated") - average("control")
            writer.writerow([row["sample_id"], f"{delta:.6f}", f"{delta-observed:.6f}"])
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
