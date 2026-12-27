# A base-R practical; reads simulated library-level data, not real expression.
args <- commandArgs(trailingOnly = FALSE)
script <- sub("^--file=", "", grep("^--file=", args, value = TRUE)[1L])
root <- normalizePath(file.path(dirname(script), "../.."))
x <- read.delim(file.path(root, "datasets/synthetic/library_qc.tsv"), stringsAsFactors=FALSE)
stopifnot(nrow(x) == 12L, all(x$total_reads >= 0),
          all(x$q30_pct >= 0 & x$q30_pct <= 100),
          !anyDuplicated(x$sample_id))
x$group <- factor(x$group, levels=c("control", "treated"))
summary <- data.frame(
  group=levels(x$group),
  n=as.integer(table(x$group)),
  mean_reads=as.numeric(tapply(x$total_reads, x$group, mean)),
  median_reads=as.numeric(tapply(x$total_reads, x$group, median))
)
dir.create(file.path(root, "results/tables"), recursive=TRUE, showWarnings=FALSE)
dir.create(file.path(root, "results/figures"), recursive=TRUE, showWarnings=FALSE)
write.table(summary, file.path(root, "results/tables/r_group_summary.tsv"),
            sep="\t", row.names=FALSE, quote=FALSE)
png(file.path(root, "results/figures/r_group_yield.png"), width=1200, height=820, res=150)
par(mar=c(5, 5, 4, 1))
boxplot(total_reads/1e6 ~ group, data=x, outline=FALSE,
        col=c("#b9ded4", "#c7d1eb"), ylab="Total reads (millions)",
        xlab="Fictional sample group", main="Simulated library yield")
stripchart(total_reads/1e6 ~ group, data=x, vertical=TRUE, method="stack",
           add=TRUE, pch=19, col="#20394a")
mtext("Synthetic teaching data; no biological inference", side=1, line=3.6, cex=0.75)
dev.off()
print(summary)
