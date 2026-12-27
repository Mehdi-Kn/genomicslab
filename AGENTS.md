# GenomicsLab: contributor and coding-agent instructions

## Mission
Create an original, accessible, research-grade educational resource for computational biology. Prefer scientific understanding, tested examples, provenance and reproducibility over breadth or impressive-looking outputs.

## Scope and sequence
Maintain the curriculum in `curriculum.json`. Population genetics and evolutionary/comparative genomics are the final two tracks, in that order. Do not promote these earlier in the main learning path without maintainer approval.

## Scientific integrity
- Distinguish simulated, public, and restricted datasets in every lesson. Clearly label synthetic results.
- Never fabricate data, outputs, references, benchmarks, claims of significance, or execution logs.
- Use only authentic, verified citations for external factual claims. Record DOI, URL, dataset accession, license and retrieval date when applicable.
- Keep biological interpretation distinct from statistical evidence; include assumptions, limitations, confounding, and uncertainty.
- Use small public or reproducibly simulated teaching datasets. Never upload unpublished lab records, controlled-access human genomes, credentials, clinical information, institutional HPC logs, or embargoed analyses.
- Verify data redistribution terms. Link to a source rather than redistributing when terms are unclear.
- Record relevant genome build, tool versions, parameters, seeds and platform.
- Do not treat teaching results as publishable biological discoveries.

## Engineering
- Work on a feature branch; use small, descriptive commits. Do not force-push or rewrite history.
- Implement complete modules rather than silently marking outlines as finished.
- Run `python3 scripts/generate_data.py`, `python3 scripts/run_lessons.py`, and `python3 -m unittest discover -s tests -v`.
- Run `quarto render` when Quarto is available. Do not claim a render, R run, or test succeeded unless actually executed.
- Maintain cross-platform instructions; use portable relative paths. Keep scripts non-interactive where possible.
- Use the same fixed synthetic inputs for R and Python comparisons. Use fixed seeds where sampling is involved.
- Keep figure captions, axes, units, legends, contrast and accessibility readable. Never silently alter data for aesthetics.
- Keep generated artifacts small; do not commit large raw FASTQ/BAM/CRAM/VCF files. Prefer scripts, manifests, checksums and releases where allowed.
- Add tests for module outputs and data validation, including failure cases where feasible.
- Review changes for confidential information before any push. Never commit tokens or private URLs.

## Publishing
GitHub Pages deployment occurs only from main after CI succeeds; changes should be reviewed via pull requests. No public visibility changes, release publication or external data transfer without owner approval. Prefer repository-scoped authentication, not unrestricted system access.

## Definition of done
A complete module provides a biological question, learning objectives, concepts, runnable code, documented input/provenance, results, interpretation, limitations, practice, references or clearly identified further reading, and validation. Status must match current execution evidence. Never label an outline as complete.
