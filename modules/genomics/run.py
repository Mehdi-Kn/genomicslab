"""Three independent worked examples on fictional summaries, with no raw sequences."""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/tables"


def write(name, header, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / name).open("w", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)


def fraction(n, d):
    return f"{n / d:.3f}" if d else "NA"


def coverage():
    # One tuple per fictional position, counting clear and ambiguous placements.
    positions = [(4, 0), (3, 1), (0, 4), (0, 0), (2, 0), (3, 1)]
    rows = [(i, clear, ambiguous, clear + ambiguous)
            for i, (clear, ambiguous) in enumerate(positions, 1)]
    write("coverage.tsv", "position clear ambiguous all_observations", rows)
    for label, index in [("all", 3), ("clear", 1)]:
        counts = [row[index] for row in rows]
        print(label, "mean", fraction(sum(counts), len(counts)),
              "covered", sum(x > 0 for x in counts), "of", len(counts))


def variants():
    # Fictional one-based coordinates. Only two letters are represented per site.
    sites = [(1, "A", "G", 8, 2), (2, "C", "T", 1, 1),
             (3, "G", "A", 0, 0), (4, "T", "C", 5, 5)]
    rows = []
    for pos, ref, alt, a, b in sites:
        label = "region_A" if 2 <= pos <= 3 else "outside"
        rows.append((pos, ref, alt, a, b, a+b, fraction(b, a+b), label))
        print(pos, label, fraction(b, a+b), "of", a+b)
    write("site_evidence.tsv", "position ref alt ref_count alt_count depth alt_fraction feature", rows)


def benchmark():
    # IDs represent pre-adjudicated events. Each tuple gives truth and report membership.
    events = [("D1", "DEL", 120, 1, 1), ("D2", "DEL", 240, 1, 0),
              ("D3", "DEL", 800, 1, 1), ("D4", "DEL", 900, 0, 1),
              ("I1", "INS", 150, 1, 1), ("I2", "INS", 200, 0, 1),
              ("I3", "INS", 650, 1, 0), ("I4", "INS", 720, 1, 0)]
    write("events.tsv", "event class size_bp truth reported", events)
    rows = []
    for kind in ("DEL", "INS"):
        for large in (False, True):
            subset = [(t, r) for _, k, size, t, r in events
                      if k == kind and (size >= 500) == large]
            tp, fp, fn = (subset.count(pair) for pair in [(1, 1), (0, 1), (1, 0)])
            rows.append((kind, ">=500" if large else "<500", tp, fp, fn,
                         fraction(tp, tp+fp), fraction(tp, tp+fn)))
            print(*rows[-1])
    write("benchmark.tsv", "class size_bp TP FP FN precision recall", rows)


if __name__ == "__main__":
    lessons = {"05": coverage, "06": variants, "07": benchmark}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("module", choices=lessons)
    lessons[parser.parse_args().module]()
