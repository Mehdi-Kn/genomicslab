"""Recompute student-facing comparisons from the public result tables."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "website/assets/reasoning-data.html"


def table(number):
    with (ROOT / f"results/tables/public{number:02}.tsv").open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def comparisons():
    choices = {}
    chicks = table(1)
    scenarios = {}
    for k in range(5):
        subset = [r for r in chicks if int(r["diet"]) != k]
        start = sum(int(r["baseline"]) for r in subset)
        end = sum(int(r["day21"]) for r in subset)
        scenarios[f"Omit diet {k}" if k else "All diets"] = (
            f"{end} of {start} chicks measured on day 21 ({100*end/start:.1f}%)."
        )
    choices["01"] = scenarios
    choices["02"] = {
        r["dose_mg"]
        + " mg per day": f"Orange juice {r['OJ']} minus ascorbic acid {r['VC']} gives {float(r['OJ_minus_VC']):+.2f} length units."
        for r in table(2)
    }
    choices["03"] = {
        r[
            "species"
        ]: f"{r['inside']} of {r['n']} flowers ({100*int(r['inside'])/int(r['n']):.0f}%) fall in the shared interval."
        for r in table(3)
    }
    choices["04"] = {
        r["contrast"]
        + " · "
        + label: f"Mean difference {r['difference']}. P = {float(r[key]):.5f}, {'below' if float(r[key])<.05 else 'above'} 0.05."
        for r in table(4)
        for key, label in [
            ("exact_raw", "Exact, unadjusted"),
            ("exact_holm", "Exact, Holm"),
            ("welch_holm", "Welch, Holm"),
        ]
    }
    choices["05"] = {
        r[
            "library"
        ]: f"Residual {round(float(r['residual_M'])*1e6):+,} reads. {'Outside' if abs(float(r['residual_M']))>.5 else 'Within'} the half-million rounding allowance."
        for r in table(5)
    }
    for i, unit in [(6, "alternate alleles"), (7, "structural variant loci")]:
        rows = table(i)
        total = sum(int(r["count"]) for r in rows)
        choices[f"{i:02}"] = {
            r[
                "class"
            ]: f"{int(r['count']):,} of {total:,} {unit} ({100*int(r['count'])/total:.4f}%). All other classes combined contribute {total-int(r['count']):,}."
            for r in rows
        }
    choices["08"] = {
        "Adjusted P below "
        + r[
            "adjusted_p_below"
        ]: f"{int(r['records']):,} comparisons include {int(r['distinct_targets']):,} genes. Counting every passing day separately adds {int(r['records'])-int(r['distinct_targets']):,} rows beyond one per gene."
        for r in table(8)
        if r["day"] == "any"
    }
    fresh, frozen = table(9)
    choices["09"] = {}
    for key, label in [
        ("mean_of_medians", "Genes per cell, mean of medians"),
        ("mean_of_depths", "Mean reads per cell"),
        ("mean_in_cells_pct", "Reads in cells (%)"),
    ]:
        a, b = float(fresh[key]), float(frozen[key])
        delta = (
            f"{b-a:+.2f} percentage points"
            if key.endswith("pct")
            else f"{100*(b/a-1):+.1f}% relative to fresh"
        )
        choices["09"][label] = f"Fresh {a:,.9g}, frozen {b:,.9g}. Change {delta}."
    choices["10"] = {
        r[
            "land"
        ]: f"Shannon diversity near the river {r['near']}, farther away {r['far']}. Far minus near gives {float(r['difference']):+.2f}."
        for r in table(10)
    }
    structures = table(11)
    choices["11"] = {
        r[
            "entry"
        ]: f"Released in {r['year']}. Resolution {r['angstrom']} Å with {r['atoms']} deposited atoms. Spacing is {float(r['angstrom'])/float(structures[0]['angstrom']):.2f} times that of 1CRN."
        for r in structures
    }
    gap = int(table(12)[0]["residual"])
    choices["12"] = {
        f"Allow up to {n} sequences": f"Difference {gap:+d} sequences. Allowed difference {n}. {'Flag for review' if abs(gap)>n else 'Within tolerance'}. The source values remain unchanged."
        for n in (0, 1, 2, 3, 5)
    }
    groups = table(13)[:-2]
    choices["13"] = {}
    for threshold in (6, 7, 8, 9, 10):
        subset = [r for r in groups if int(r["n"]) >= threshold]
        higher = sum(float(r["difference"]) > 0 for r in subset)
        choices["13"][
            f"At least {threshold} seedlings"
        ] = f"Observed heterozygosity exceeds expected in {higher} of {len(subset)} groups ({100*higher/len(subset):.1f}%)."
    families = table(14)
    choices["14"] = {}
    for size, label in enumerate(
        ["Core only", "Core + softcore", "All except private", "All families"], 1
    ):
        count = sum(int(r["families"]) for r in families[:size])
        total = int(families[0]["computed_total"])
        choices["14"][
            label
        ] = f"{count:,} of {total:,} families retained ({100*count/total:.2f}%). {total-count:,} excluded."
    return choices


def render():
    prompts = json.loads((ROOT / "modules/public/reasoning.json").read_text())
    data = comparisons()
    if set(data) != set(prompts):
        raise ValueError("Missing reasoning exercise")
    for key, options in data.items():
        prompts[key]["options"] = options
    payload = json.dumps(prompts, ensure_ascii=False, indent=2).replace("<", "\\u003c")
    return (
        '<script type="application/json" id="reasoning-data">\n'
        + payload
        + "\n</script>\n"
    )


if __name__ == "__main__":
    DEST.write_text(render())
