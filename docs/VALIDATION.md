# Initial validation

The build used Python 3.12.16 and matplotlib 3.10.8.

- Generated the fictional dataset: 12 samples.
- Bash QC: 10 PASS and 2 REVIEW.
- Python QC: identical classification to Bash.
- Exact permutation test: 924 assignments, observed difference 418333.333333 reads, two-sided p=0.002164502.
- Seven automated tests passed (input validation, thresholds, duplicate IDs, cross-language result agreement, exact test, equal groups and teaching fixture).
- Curriculum sequence and source links validated.
- All 19 QMD pages parsed as Markdown by Pandoc. This checks source structure, not Quarto layouts or website deployment.
- Rscript and Quarto CLI unavailable during this build; R analysis and final Quarto render remain unverified. The configured CI requires both before publication.
- GitHub remote not created or pushed during this build.

The numbers above describe an intentionally fictional teaching dataset; they are not scientific discoveries.
