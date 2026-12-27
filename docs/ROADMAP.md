# Release roadmap

All fourteen modules now contain runnable introductory examples. The sections below describe the broader release goals. The examples do not establish production pipeline readiness.
Each module now includes a [public data companion](../website/public-data.qmd). The companions check reported numbers and explore alternative interpretations using R observations, published statistics and structure metadata. Raw-data reproduction remains outside this validation.


- Modules 08–11 cover RNA denominators, donor weighting, microbial composition and schematic structural comparison.
- Module 12 runs local rebuilds and illustrates task scheduling. No cluster, container or workflow engine is required.
- Modules 13–14 cover diploid summaries, a descriptive diversity partition, unrooted splits and resampling. Genome-wide inference and model-based trees remain extensions.

## v0.1 — foundation
- Original Quarto structure, curriculum inventory, contributor guidance and repository CI.
- Linux, R, Python and statistics practicals on one fictional QC dataset.
- Bash, R and Python script execution, automated tests, Quarto rendering and rendered-link checks passed in GitHub Actions. Further maintainers' review is needed before public launch.

## v0.2 — genomic data

Introductory summary-table practicals are available for modules 05–07. They cover placement ambiguity, site evidence and interval annotation, and pre-matched structural event benchmarking. The following extensions remain open for raw-data work and broader validation.

- NGS: read QC and alignment interpretation.
- Small variants: filtering, normalization and annotation.
- Long reads: one public or simulated benchmarking fixture, reporting performance by variant class.

## v0.3 — omics
- Bulk/small RNA sequencing, single-cell QC and inference, metagenomics and structural bioinformatics.
- Document replication, compositionality and batch effects where relevant.

## v0.4 — research engineering
- Build Snakemake and Nextflow versions of a modest pipeline; document clean environments, containers and HPC scheduling.

## v0.5+ — final advanced tracks
- Population genetics: QC, LD pruning, PCA, diversity, F-statistics, ancestry-model sensitivity and demographic simulation.
- Evolutionary/comparative genomics: homology, alignments, phylogenetic uncertainty, orthology, synteny, selection and conservation.
- Finish with integrative capstone and reviewed release.

## Completion checklist
A module needs a question, prerequisites, learning objectives, theory, data provenance, runnable scripts, generated outputs, interpretation and limitations, exercises, trustworthy references or further reading, tests, and successful execution logs. Planned modules must remain clearly marked until reviewed.

## Applied exercises

The practice studio covers all 14 lessons. Modules 01–03 and 05–14 each have a second numerical exercise with a generated comparison table and chart. Module 04 contributes its existing sample-size planning case. A local browser test checks every answer control and completion record. These exercises remain distinct from the unimplemented larger release goals above.
