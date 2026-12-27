"""Regenerate statistics figures and deterministic download bundle."""
import csv
import io
import math
import os
import zipfile
from statistics import NormalDist, mean, median, stdev
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from case import ROOT, OUT, plants
from run import exact_test

os.environ["SOURCE_DATE_EPOCH"] = "946684800"
plt.rcParams.update({"font.size":11, "svg.fonttype":"none", "svg.hashsalt":"genomicslab",
                     "pdf.fonttype":42, "axes.spines.top":False,"axes.spines.right":False,
                     "axes.spines.left":False,"axes.edgecolor":"#b0bdc9"})
navy,teal,rust,shade = "#193957","#006f69","#ad4125","#deefe9"
figures = ROOT / "results/figures"
figures.mkdir(exist_ok=True, parents=True)


def rows(table):
    with (OUT / f"{table}.tsv").open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def plot(number, title, origin="Synthetic"):
    global fig, ax, stem
    stem = f"stats{number:02}"
    fig, ax = plt.subplots(figsize=(9,3.8), layout="constrained")
    ax.grid(axis="y",color="#e1e9eb")
    ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=5)
    ax.set_title(title,fontsize=14,weight="bold",color=navy,loc="left",pad=18)
    ax.set_title(origin,fontsize=9,color=teal,loc="right",pad=18)


def save():
    fig.savefig(figures / (stem+".png"),dpi=180)
    for kind in ("svg","pdf"):
        stream = io.BytesIO()
        fig.savefig(stream,format=kind)
        archive.writestr(zipfile.ZipInfo(stem+"."+kind),stream.getvalue(),zipfile.ZIP_DEFLATED)
    plt.close(fig)


def bars(labels, vals, title):
    rects=ax.bar(labels, vals, width=.6, color=[teal,navy,rust]*len(vals))
    ax.bar_label(rects, fmt="%.3g",padding=5)
    ax.margins(y=.24)
    ax.set_ylabel(title)


def interval(y, left, center, right):
    ax.plot([left,right],[y,y],color=navy,lw=3)
    ax.scatter(center,y,s=95,color=teal,edgecolor="white",zorder=3)


if __name__ == "__main__":
    data = rows("python_qc")
    x = [int(r["total_reads"]) for r in data]
    a,b = x[:6],x[6:]
    with zipfile.ZipFile(ROOT/"results/statistics-figures.zip","w") as archive:
        plot(1,"Twelve libraries can describe different designs","Hypothetical")
        for i in range(12):
            ax.scatter(i,1,s=450,facecolor=teal,edgecolor=navy)
            ax.text(i,1,str(i+1),color="white",ha="center",va="center")
            ax.scatter(i,0,s=450,facecolor=[teal,navy][(i//2)%2],edgecolor=navy)
            ax.text(i,0,str(i//2+1),color="white",ha="center",va="center")
            if i%2==0:
                ax.plot([i,i+1],[0,0],color=navy,lw=4,zorder=0)
        ax.set(yticks=[0,1],yticklabels=["Six donors\ntwo libraries each","Twelve donors\none library each"],
               xticks=[],ylim=(-.55,1.55),xlabel="Each circle is one library. Numbers identify donors.")
        save()
        plot(2,"Look for overlap before summarizing")
        for i,group in enumerate((a,b)):
            ax.scatter([z/1000 for z in group],[i]*6,color=[navy,teal][i],s=75)
            ax.axvline(mean(group)/1000,color=[navy,teal][i],ls="--")
        ax.set(yticks=[0,1],yticklabels=["Control","Treated"],ylim=(-.5,1.5),xlabel="Thousands of reads per library · dashed lines show means")
        save()
        plot(3,"The contrast depends on the question")
        bars(["Mean difference","Median difference","Passing libraries\nmean difference"],
             [(mean(b)-mean(a))/1000,(median(b)-median(a))/1000,(mean(b)-mean([z for z in a if z>=1e6]))/1000],
             "Thousand reads")
        save()
        plot(4,"Where does the standard error come from?")
        bars(["Control SD","Treated SD","SE of the difference"],[stdev(a)/1000,stdev(b)/1000,
              math.sqrt((stdev(a)**2+stdev(b)**2)/6)/1000],"Thousand reads")
        save()
        plot(5,"More independent units reduce the standard error","Model")
        ns=list(range(2,51))
        ax.plot(ns,[math.sqrt(2/n)*150 for n in ns],lw=3,color=teal)
        for n in [6,24]:
            y=math.sqrt(2/n)*150
            ax.scatter(n,y,s=65,color=rust,zorder=3)
            ax.annotate(f"n = {n}   ·   {y:.1f}",(n,y),xytext=(10,6),textcoords="offset points")
        ax.set(xlabel="Independent observations per group",ylabel="SE in thousands of reads")
        save()
        plot(6,"An interval for the mean difference")
        r=rows("welch_interval")[0]
        lo,mid,hi=[float(r[k])/1000 for k in ["lower95_reads","difference_reads","upper95_reads"]]
        interval(0,lo,mid,hi)
        for v in (lo,mid,hi):
            ax.text(v,.16,f"{v:,.1f}",ha="center")
        ax.axvline(0,ls=":",color=navy)
        ax.axvline(300,ls="--",color=rust,label="Illustrative target of 300,000")
        ax.legend(frameon=False,loc="lower right")
        ax.set(yticks=[],ylim=(-.7,.7),xlim=(-50,720),xlabel="Treated minus control · thousands of reads")
        save()
        plot(7,"Six equally likely ways to deal four cards","Model")
        d=[-2,-1,0,0,1,2]
        bars(["1 + 2","1 + 3","1 + 4","2 + 3","2 + 4","3 + 4"],d,"Difference of means")
        ax.axhline(0,color=navy,lw=.8)
        ax.set_xlabel("Cards in the first pile")
        save()
        plot(8,"Ordered label assignments reveal both tails")
        obs,p,null=exact_test(x,list(range(6,12)),6)
        ax.plot(range(1,925),[v/1000 for v in sorted(null)],color=navy,lw=2)
        ax.scatter([1,924],[-obs/1000,obs/1000],s=70,zorder=3,color=rust)
        ax.set(xlabel="Rank among 924 assignments",ylabel="Gap in thousands of reads")
        save()
        plot(9,"Resolution improves with independent units","Model")
        ns=range(2,11)
        ax.semilogy(ns,[2/math.comb(2*n,n) for n in ns],"o-",color=teal,lw=2,label="Unrestricted, balanced")
        ax.semilogy(ns,[2/2**n for n in ns],"s--",color=rust,lw=2,label="Within pairs")
        ax.set(xlabel="Units in each group or number of pairs",ylabel="Smallest possible two-sided P")
        ax.legend(frameon=False)
        save()
        plot(10,"How much does each omission move the estimate?")
        influence=rows("influence")
        changes=[float(r["change_reads"])/1000 for r in influence]
        ax.bar([r["omitted_id"] for r in influence],changes,color=[navy]*6+[teal]*6)
        ax.axhline(0,color=navy,lw=.8)
        ax.set(xlabel="Library omitted",ylabel="Change in thousands of reads")
        save()
        plot(11,"Changing the cutoff changes the sample")
        cuts=list(range(800,1501,10))
        for g,label,c,m in [(a,"Control",navy,"-"),(b,"Treated",teal,"--")]:
            ax.step(cuts,[sum(z>=1000*t for z in g) for t in cuts],where="pre",label=label,color=c,lw=2.5,ls=m)
        ax.set(xlabel="Minimum yield in thousands of reads · no Q30 filter",ylabel="Libraries retained",ylim=(-.2,7))
        ax.legend(loc="lower left",frameon=False)
        save()
        plot(12,"A larger family gives more chances for a false alarm","Model")
        ns=range(1,101)
        ax.plot(ns,[100*(1-.95**n) for n in ns],color=rust,lw=3)
        ax.axhline(5,color=navy,ls="--")
        ax.set(xlabel="Number of independent true null hypotheses",ylabel="At least one rejection (%)",ylim=(0,102))
        save()
        plot(13,"Dry weight in the three groups","R · PlantGrowth")
        for i,(group,z) in enumerate(plants().items()):
            ax.scatter([j/100 for j in z],[i]*len(z),s=52,alpha=.85,color=[navy,teal,rust][i])
            ax.plot([mean(z)/100]*2,[i-.25,i+.25],color=navy,lw=2)
        ax.set(yticks=range(3),yticklabels=["Control","Treatment 1","Treatment 2"],xlabel="Dry weight in recorded units · vertical ticks show means")
        save()
        plot(14,"Three differences and pointwise 95% intervals","R · PlantGrowth")
        plant=rows("plant_welch")
        for i,r in enumerate(plant):
            interval(i,*[float(r[k]) for k in ("lower","difference","upper")])
        ax.axvline(0,ls="--",color=rust)
        ax.set(yticks=range(3),yticklabels=[r["contrast"] for r in plant],ylim=(-.5,2.5),xlabel="Difference in recorded dry weight · Welch intervals")
        save()
        plot(15,"Which comparisons survive adjustment?","R · PlantGrowth")
        for i,r in enumerate(plant):
            x1,x2=float(r["raw_p"]),float(r["holm_p"])
            ax.plot([x1,x2],[i,i],lw=2,color=navy)
            ax.scatter(x1,i,s=140,facecolor="white",edgecolor=navy,zorder=3,label="Raw" if i==0 else None)
            ax.scatter(x2,i,s=44,marker="D",color=teal,zorder=4,label="Holm" if i==0 else None)
        ax.axvline(.05,ls="--",color=rust)
        ax.set(yticks=range(3),yticklabels=[r["contrast"] for r in plant],ylim=(-.5,2.5),xlabel="Two-sided Welch P value · dashed line at 0.05")
        ax.legend(frameon=False,loc="upper right")
        save()
