# Initial validation

The build used Python 3.12.16 and matplotlib 3.10.8.

- Generated the fictional dataset: 12 samples.
- Bash QC: 10 PASS and 2 REVIEW.
- Python QC: identical classification to Bash.
- Exact permutation test: 924 assignments, observed difference 418333.333333 reads, two-sided p=0.002164502.
- Seven automated tests passed (input validation, thresholds, duplicate IDs, cross-language result agreement, exact test, equal groups and teaching fixture).
- Curriculum sequence and source links validated.
- All 19 QMD pages parsed as Markdown by Pandoc. This checks source structure, not Quarto layouts or website deployment.
- Rscript and Quarto CLI were unavailable during the initial local build; both were subsequently validated in GitHub Actions.

## GitHub Actions validation

[Workflow run 52053489935](https://github.com/Mehdi-Kn/genomicslab/actions/runs/52053489935) completed successfully on the foundation commit. R, Python and shell analyses executed; seven original tests passed; the complete Quarto website rendered and rendered-module and relative-link validation passed. The generated R summary and figure were retrieved from the validated-results artifact and checked into the repository. The R summary is 1,153,333.33 reads (control mean) and 1,571,666.67 reads (treated mean), each based on six fictional samples. Pages deployment was intentionally skipped. A subsequent test validates the R result against the synthetic input.

The numbers above describe an intentionally fictional teaching dataset; they are not scientific discoveries.
