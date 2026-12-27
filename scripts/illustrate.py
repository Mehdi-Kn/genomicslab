"""Render one two-panel teaching figure per lesson from regenerated TSVs."""
import csv
import math
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1] / "results"
INK, TEAL, RED, GOLD = "#18344a", "#08756f", "#b34224", "#ba8217"
plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.spines.left": False, "axes.edgecolor": "#95a6af"})


def read(name):
    with (ROOT / f"tables/{name}.tsv").open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def col(key):
    return [float(r[key]) if r[key] != "NA" else float("nan") for r in rows]


def panel(n, title):
    global fig, a, b
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.25), layout="constrained")
    fig.suptitle(f"{n:02}    /    {title}     ·     Synthetic example", fontsize=15, weight="bold")
    for ax in (a, b):
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#dce6eb")
        ax.tick_params(length=0, pad=6)


def bars(ax, labels, values, ylabel, heading, colors=TEAL, fmt=".2f"):
    ax.set_title(("A   " if ax is a else "B   ") + heading, loc="left", weight="bold", pad=12)
    ax.set_ylabel(ylabel)
    rects = ax.bar(range(len(labels)), values, color=colors, width=.64)
    ax.set_xticks(range(len(labels)), labels)
    ax.set_xlim(-0.55, len(labels)-0.45)
    ax.margins(y=.22)
    ax.bar_label(rects, labels=[format(v, fmt) for v in values], padding=4, fontsize=9)


def finish(n):
    (ROOT / "figures").mkdir(exist_ok=True)
    fig.savefig(ROOT / f"figures/lesson{n:02}.png", dpi=170, facecolor="white")
    plt.close(fig)


rows = read("python_qc")
ids = [r["sample_id"] for r in rows]
colors = [RED if r["qc_status"] == "REVIEW" else TEAL for r in rows]
panel(1, "Two measurements on the same libraries")
for ax, values, label, title, threshold in [
        (a, [x/1e6 for x in col("total_reads")], "Million reads", "Library yield", 1),
        (b, col("q30_pct"), "Bases at Q30 or higher (%)", "Base quality", 90)]:
    ax.set_title(title, loc="left", weight="bold")
    ax.scatter(ids, values, c=colors, s=53)
    ax.axhline(threshold, color=INK, ls="--")
    ax.set_ylabel(label)
    ax.tick_params(axis="x", rotation=55)
finish(1)

panel(2, "Which summary changes when C05 loses 60,000 reads?")
from statistics import median
x = [int(r["total_reads"])/1000 for r in rows if r["group"] == "control"]
y = [v - 60 if v == min(x) else v for v in x]
for ax, stat, title in [(a, mean, "Mean"), (b, median, "Median")]:
    bars(ax, ["Original", "What if?"], [stat(x), stat(y)], "Thousand reads", title, [TEAL, INK])
finish(2)

panel(3, "A stricter threshold changes who remains")
for ax, group in [(a, "control"), (b, "treated")]:
    passed = [sum(r["group"] == group and int(r["total_reads"]) >= t and float(r["q30_pct"]) >= 90
                  for r in rows) for t in (1000000, 1400000, 1500000)]
    bars(ax, ["1.0 M", "1.4 M", "1.5 M"], passed, "Libraries passing", group.title(), TEAL, ".0f")
    ax.set_ylim(0, 7)
finish(3)

panel(4, "Selection changes the contrast")
groups = [[int(r["total_reads"])/1000 for r in rows if r["group"] == "control"
           and (not filtered or r["qc_status"] == "PASS")] for filtered in (False, True)]
treated = mean(int(r["total_reads"])/1000 for r in rows if r["group"] == "treated")
for ax, values, title in [(a, list(map(mean, groups)), "Control mean"), (b, [treated-mean(g) for g in groups], "Treated minus control")]:
    bars(ax, ["All libraries", "Passing only"], values, "Thousand reads", title, [INK, RED], ".1f")
finish(4)

rows = read("coverage")
panel(5, "A gap can appear after checking placement")
for ax, key, title in [(a, "all_observations", "All placements"), (b, "clear", "Clear placements")]:
    bars(ax, range(1, 7), col(key), "Depth", title, TEAL, ".0f")
    ax.set_xlabel("Reference position")
finish(5)

rows = read("site_evidence")
panel(6, "Equal fractions can hide unequal counts")
bars(a, range(1, 5), col("depth"), "Observations", "Total evidence", INK, ".0f")
bars(b, range(1, 5), [100*x for x in col("alt_fraction")], "ALT (%)", "Alternative letter", TEAL, ".0f")
b.text(2, 2, "NA", ha="center")
for ax in (a,b):
    ax.set_xlabel("Position")
finish(6)

rows = read("benchmark")
panel(7, "Structural events by type and size")
for ax, metric in [(a, "precision"), (b, "recall")]:
    bars(ax, ["DEL\n<500", "DEL\n≥500", "INS\n<500", "INS\n≥500"],
         [100*x for x in col(metric)], "Percent", metric.title(), [INK, INK, TEAL, TEAL], ".0f")
    ax.set_yticks(range(0, 101, 20))
    ax.set_xlabel("Event type and size (bp)")
a.text(3, 4, "NA", ha="center")
finish(7)

rows = read("rna")
panel(8, "Depth and relative RNA abundance")
for ax, assay in [(a,"bulk"), (b,"small")]:
    vals = [float(r["cpm"])/1000 for r in rows if r["assay"] == assay]
    bars(ax, ["A1","A2","B1","B2"], vals, "Thousands of counts per million",
         assay.title()+" RNA", [INK,INK,TEAL,TEAL], ".0f")
finish(8)

rows = read("cells")
panel(9, "Which group has more marker-positive cells?")
bars(a, [r["donor"] for r in rows], col("percent"), "Positive cells (%)", "Each donor", [INK,INK,TEAL,TEAL], ".0f")
pool = [100*sum(col("positive")[i:i+2])/sum(col("cells")[i:i+2]) for i in (0,2)]
bars(b, ["A\npooled","B\npooled","A\nequal","B\nequal"], pool+[mean(col("percent")[:2]),mean(col("percent")[2:])],
     "Positive cells (%)","Pooled or equal donor weight", [INK,TEAL,INK,TEAL], ".0f")
for ax in (a,b):
    ax.set_ylim(0,100)
finish(9)

rows = read("community")
panel(10, "Different totals can give the same proportions")
for ax, relative in [(a,False),(b,True)]:
    base = [0]*3
    for label, color in zip("XYZ", (TEAL, INK, GOLD)):
        vals = [100*v/t if relative else v for v,t in zip(col(label),col("total"))]
        ax.bar(["S1","S2","S3"], vals, bottom=base, color=color, label=label, width=.6)
        for i,v in enumerate(vals):
            ax.text(i, base[i]+v/2, f"{label}  {v:g}", ha="center", va="center", color="white" if label!="Z" else "black")
        base = [x+y for x,y in zip(base,vals)]
    ax.set_title("B   Relative share (%)" if relative else "A   Invented absolute units", loc="left", weight="bold")
finish(10)

rows = read("structure")
panel(11, "A flexible-looking end dominates a distance summary")
bars(a, range(1,7), col("displacement_A"), "Displacement (Å)", "Paired point distances", [INK]*4+[RED]*2, ".0f")
a.set_xlabel("Point index")
bars(b, ["Core (1–4)", "All (1–6)"], [mean(x*x for x in col("displacement_A")[:i])**.5 for i in (4,6)],
     "RMS displacement (Å)", "Same coordinates, different subsets", [INK,RED])
finish(11)

rows = read("schedule")
panel(12, "Parallel work and the final dependency")
for i, key in enumerate(["start05","start06","start07","join_start"]):
    a.barh(i, [6,4,3,2][i], left=col(key)[1], color=[TEAL,INK,GOLD,RED][i])
a.set_yticks(range(4), ["05","06","07","Join"])
a.invert_yaxis()
a.set_xlabel("Simulated minutes")
a.set_title("A   Two workers", loc="left", weight="bold")
bars(b, ["1 worker","2 workers","3 workers"], col("finish"), "Simulated minutes", "Total elapsed time", TEAL, ".0f")
finish(12)

rows = read("population")
panel(13, "Allele frequencies and genotype pairs")
for ax, key, title in [(a, "freq_Y", "Frequency of Y"), (b, "observed_H", "Observed heterozygosity")]:
    bars(ax, [r["locus"]+"\n"+r["group"] for r in rows], col(key), "Proportion", title, [INK, TEAL]*3, ".2f")
for ax in (a,b):
    ax.set_yticks([0, .25, .5, .75, 1])
finish(13)

rows = read("patterns")
panel(14, "From site patterns to resampled winners")
labels = ["AB|CD","AC|BD","AD|BC"]
bars(a, labels+["Constant"], [sum(r["pattern"]==v for r in rows) for v in labels+["constant"]],
     "Columns", "Observed patterns", [TEAL, INK, GOLD, RED], ".0f")
rows = read("support")
bars(b, labels+["Tie"], [100*x for x in col("fraction")], "Resamples (%)", "Unique winner or tie", [TEAL, INK, GOLD, RED], ".1f")
finish(14)

# Supplementary concept figures. The diagrams illustrate the same fictional inputs.
def concept(title, height=3.5):
    canvas, ax = plt.subplots(figsize=(10, height), layout="constrained")
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4)
    ax.set_title(title + "   ·   Synthetic example", loc="left", weight="bold", fontsize=14)
    return canvas, ax


def export(canvas, n):
    canvas.savefig(ROOT / f"figures/concept{n:02}.png", dpi=155, facecolor="white")
    plt.close(canvas)


canvas, ax = concept("08    /    The denominator behind each fold change")
for x, title in zip([1.1, 3.7, 6.4, 8.9], ["Comparison", "Feature ratio", "Total ratio", "Share ratio"]):
    ax.text(x, 3.3, title, ha="center", weight="bold")
rows = read("rna")
for y, i in [(2.25, 0), (1.05, 4)]:
    first, second = rows[i], rows[i+2]
    ax.text(1.1, y, first["assay"].title()+"  B1 / A1", ha="center", va="center")
    for x, key in zip([3.7, 6.4, 8.9], ["feature_count", "library_total", "cpm"]):
        v, u = float(second[key]), float(first[key])
        ax.text(x, y, f"{v:,.0f} / {u:,.0f} = {v/u:g}×", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=.65", fc="#e0f0ed" if key=="cpm" else "#e9eff4", ec="none"))
    ax.text(5.05,y,"÷",ha="center",va="center",fontsize=19)
    ax.text(7.71,y,"=",ha="center",va="center",fontsize=18)
export(canvas, 8)

canvas, ax = concept("09    /    One dot represents one captured cell")
for j, row in enumerate(read("cells")):
    y = 3.3 - j*.88
    ax.text(.1, y, row["donor"], weight="bold", va="center")
    n, p = int(row["cells"]), int(row["positive"])
    for k in range(n):
        ax.scatter(.8 + .23*(k%30), y+.2-.2*(k//30), s=30,
                   facecolor=TEAL if k<p else "white", edgecolor=TEAL if k<p else "#879bad")
    ax.text(8, y, f"{p} of {n} positive", va="center")
ax.text(.1,.03,"Filled = marker positive       Open = marker negative", fontsize=9)
export(canvas,9)

canvas, ax = plt.subplots(figsize=(9,3.6),layout="constrained")
shares = [i/200 for i in range(201)]
def entropy(v):
    return -sum(x*math.log(x) for x in v if x)
ax.plot(shares,[entropy([x,(1-x)/2,(1-x)/2]) for x in shares],color=TEAL,lw=3)
ax.scatter([1/3], [math.log(3)],color=RED,zorder=3)
ax.annotate("All three groups equal",(1/3,math.log(3)),xytext=(.47,1.03),
            arrowprops=dict(arrowstyle="->",color=INK))
ax.set(xlabel="Share of X when Y and Z divide the remainder equally",ylabel="Shannon diversity (nats)",ylim=(0,1.23))
ax.set_title("10    /    How balance affects diversity   ·   Hypothetical mixture",loc="left",weight="bold")
export(canvas,10)

rows = read("structure")
canvas = plt.figure(figsize=(9,4.4),layout="constrained")
ax = canvas.add_subplot(projection="3d")
for letter, color, marker in [("a", INK, "o"), ("b", RED, "^")]:
    ax.plot(*[col(letter+k) for k in "xyz"], color=color, marker=marker, lw=2,
            label="Model "+letter.upper())
for i,r in enumerate(rows,1):
    x,y,z = [float(r[k]) for k in ("ax","ay","bz")]
    ax.plot([x,x],[y,y],[0,z],ls=":",color=TEAL)
    ax.text(x,y,z+.35,str(i),fontsize=9)
ax.set(xlabel="x (Å)",ylabel="y (Å)",zlabel="z (Å)",zlim=(0,7))
ax.set_xticks([0,2,4])
ax.set_yticks([0,4,8,12])
ax.set_zticks([0,2,4,6])
ax.set_box_aspect((4,12,7))
ax.view_init(23,-36)
ax.legend(loc="upper left",bbox_to_anchor=(-.28,.85),frameon=False)
canvas.suptitle("11    /    Six schematic points in a common frame",weight="bold")
export(canvas,11)

canvas, ax = concept("12    /    Dependencies inside each independent build")
for y, label, artifact in [(3.3,"05","Coverage"), (2,"06","Site evidence"), (.7,"07","Events + scores")]:
    for x, word in [(1.4,"Task "+label), (5,artifact)]:
        ax.text(x,y,word,ha="center",va="center",bbox=dict(boxstyle="round,pad=.6",fc="#e3f0ed",ec=TEAL))
    for x1,y1,x2,y2 in [(2,y,3.9,y),(6.05,y,8.05,2)]:
        ax.annotate("",(x2,y2),(x1,y1),arrowprops=dict(arrowstyle="->",color=INK))
ax.text(8.9,2,"Check all\nfour files",ha="center",va="center",color="white",
        bbox=dict(boxstyle="round,pad=.7",fc=INK))
export(canvas,12)

canvas, ax = concept("13    /    Eight allele copies, four pairs per group at L2")
for j, row in enumerate(read("population")[2:4]):
    y=2.9-j*1.7
    ax.text(.15,y,"Group "+row["group"],va="center",weight="bold")
    pairs=[gt for gt in ("XX","XY","YY") for _ in range(int(row[gt]))]
    for i, pair in enumerate(pairs):
        center = 2.3+1.6*i
        ax.plot([center-.26,center+.26],[y,y],lw=3,color="#8b999e")
        for x, allele in zip([center-.26,center+.26],pair):
            ax.scatter(x,y,s=710,color=INK if allele=="X" else TEAL,zorder=2)
            ax.text(x,y,allele,ha="center",va="center",weight="bold",color="white")
    ax.text(8,y,f"{pairs.count('XY')} of 4 are XY",va="center")
export(canvas,13)

canvas, ax = concept("14    /    Three possible unrooted splits for four taxa")
for i, label in enumerate(["AB|CD","AC|BD","AD|BC"]):
    x = 1.7 + i*3.3
    ax.plot([x-.45,x+.45],[2,2],lw=4,color=RED)
    for k, taxon in enumerate(label.replace("|","")):
        side = -1 if k<2 else 1
        top = 1 if k%2==0 else -1
        ax.plot([x+side*.45,x+side*1.02],[2,2+top*.8],lw=2,color=INK)
        ax.text(x+side*1.18,2+top*.88,taxon,ha="center",va="center",weight="bold")
    ax.text(x,.35,label,ha="center",fontsize=13,color=TEAL,weight="bold")
export(canvas,14)
