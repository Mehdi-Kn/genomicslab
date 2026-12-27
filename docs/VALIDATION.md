# Validate the current course

Run `python scripts/reproduce.py` from an activated environment. It rebuilds analyses in a new directory, runs the automated tests and checks source links, page generation, relative links, image descriptions and reference tables. Save the manifest path printed at completion. The optional browser checks in the README test the rendered controls separately.

## Historical foundation validation

The counts and software versions below refer to the original foundation release only.

### Initial validation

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

## Public data validation

Use the [public data lab](../website/public-data.qmd) and [source manifest](../modules/public/sources.json) together. The manifest distinguishes original download hashes from the hashes of the selected fields used offline. R fingerprints apply to tab-separated output from the installed datasets package.

- Run `python modules/public/extract.py` to check the local inputs. Add `--remote` to repeat extraction from Europe PMC, the PMC supplementary workbook and RCSB. Use `--cache DIRECTORY` for archived originals named by the manifest keys. These checks leave the teaching snapshots unchanged.
- Run `python scripts/reproduce.py` to regenerate the course in a temporary directory and compare every TSV with the working copy. The isolated build carries frozen public extracts, and generates synthetic inputs from source.
- Review [the tests](../tests/test_public_data.py) before accepting any changed numbers. In particular the two adjusted P thresholds reproduce different gene counts, the first frozen library exceeds the simple rounding tolerance, and the soil sequence total differs by three. Tests preserve those observations. An upstream correction warrants a new dated source record and revised interpretation.

The comparison uses the published summaries and supplemental estimates. It cannot establish that upstream sampling, annotation or statistical modeling was correct.
