# GenomicsLab

**From biological questions to reproducible computational research.**

An open, project-based curriculum spanning Linux, R, Python, statistics, sequencing, multi-omics, and advanced genomics. Every completed practical lesson is built around a biological question, reproducible inputs, executable analysis, and careful interpretation.

> **Development status:** v0.1 foundation. Four foundational practicals are implemented in Bash, R and Python. Three introductory genomic analysis exercises follow. Modules 08–14 provide worked examples on multi-omics, workflow validation, population genetics and evolution.

## Start here

[Explore human cancer RNA and six more medical studies](website/medical.qmd)

**Practice without installing software** · [Exercise index](website/practice.qmd) · [28-page practice book](output/pdf/practice.pdf) · [Editable figures](results/practice-figures.zip)

Start with one of 14 questions. Each problem asks you to calculate a number, explain the denominator and identify what the evidence cannot establish. In the book, questions occupy pages 1–14. Add 14 to the exercise number to find its solution. The rendered course checks answers in the browser, supplies hints and keeps solved exercises separate from lessons marked complete.



**Read first, install later.** Try the [statistics chapter](website/modules/04-statistics.qmd), the [printable study edition](output/pdf/statistics.pdf), or the [glossary](website/glossary.qmd). The site includes 14 interactive public data experiments, guided statistics exercises, self-check questions and a searchable glossary. The source pages on GitHub are static.

For an offline copy of the rendered site, extract the [course archive](output/GenomicsLab-study.zip) and open `index.html`. To save progress across pages, run `python3 -m http.server 8765 --bind 127.0.0.1` inside the extracted website directory and open `http://127.0.0.1:8765/`. Use Ctrl+C to stop. Progress is stored in this browser for this address only. No account is required.

**Build from source**

1. Read the [learning path](website/learning-path.qmd).
2. Set up the environment using [the installation guide](website/setup.qmd).
3. Begin with [Linux and Bash](website/modules/01-linux.qmd).
4. Continue through R, Python and statistics before choosing an omics track.

## Standalone study repositories

[Open the website](https://mehdi-kn.github.io/genomicslab/) or clone a single project. Each includes local inputs or deterministic generators, calculations, reference tables and figures. Use `python scripts/reproduce.py` after following the setup instructions in its README.

| Project | What you can reproduce | Website |
|---|---|---|
| [Learning pathway](https://github.com/Mehdi-Kn/genomicslab-learning-path) | 14 synthetic lessons and follow-up exercises | [Open lesson](https://mehdi-kn.github.io/genomicslab/website/learning-path.html) |
| [Public experiments](https://github.com/Mehdi-Kn/genomicslab-public-experiments) | 14 public studies and offline reasoning exercises | [Open lesson](https://mehdi-kn.github.io/genomicslab/website/public-data.html) |
| [Transcriptomics](https://github.com/Mehdi-Kn/genomicslab-transcriptomics) | Paired colorectal cancer RNA-seq and an Arabidopsis drought threshold study | [Cancer](https://mehdi-kn.github.io/genomicslab/website/medical.html) · [Drought](https://mehdi-kn.github.io/genomicslab/website/public/08-transcriptomics.html) |
| [Evidence guide](https://github.com/Mehdi-Kn/genomicslab-evidence) | 10 comparisons of calculated and reported values | [Open lesson](https://mehdi-kn.github.io/genomicslab/website/evidence.html) |

### RNA-seq examples

| Study | Input | Results |
|---|---|---|
| [Colorectal cancer](https://github.com/Mehdi-Kn/RNAseq-Pipeline/tree/main/examples/colorectal-cancer) | Gene counts for 18 matched pairs | [Differential expression, volcano plot and top-ten heatmap](https://mehdi-kn.github.io/genomicslab/website/medical.html) |
| [Arabidopsis drought](https://github.com/Mehdi-Kn/genomicslab-transcriptomics/tree/main/examples/arabidopsis-drought) | Published gene-level estimates at four time points | [Distinct targets at 20 thresholds](https://mehdi-kn.github.io/genomicslab/website/public/08-transcriptomics.html#explorer) |

## Reproduce the full course

From the repository root (Linux/macOS or WSL2):

```bash
conda env create -f environments/core.yml
conda activate genomicslab
python scripts/generate_data.py
python scripts/run_lessons.py --require-r
python -m unittest discover -s tests -v
quarto render
quarto preview
```

If R is not installed, omit `--require-r` to run the shell and Python practicals; the runner explicitly reports the skipped R lesson. Quarto is required to render the website and is installed separately from its official distribution.

## Verify a fresh build

After activation, run `python scripts/reproduce.py`. It builds in a new temporary directory, runs the lesson code and tests, renders Quarto and checks relative links. It compares generated TSVs with the working tree and writes software versions and SHA-256 hashes to the printed manifest path. Keep the manifest with the results. Fonts and graphics devices can change PNG bytes across platforms.

On Apple Silicon you can replace the environment creation command with `conda create -n genomicslab-locked --file environments/osx-arm64.lock` and activate `genomicslab-locked`. The lock records the validated environment's Conda packages and SHA-256 hashes. Other platforms use the portable YAML. Install Quarto separately (local validation used 1.11.10).

All four foundation scripts depend on [the shared input checks](scripts/validate_qc.py). Run from a full checkout. Partial runs without R cannot validate the full test suite. See the [data dictionary](datasets/README.md) before adapting the exercise.

## Genomic analysis exercises

Run `python modules/genomics/run.py 05`, then repeat with `06` and `07`. Each example starts from a separate fictional summary defined in the script. The exercises cover depth and breadth, alternate observations and interval annotation, and benchmarking by event class and size. They assume prior placement or event matching. Full sequencing pipelines remain future work.

## Modules 08–14

Run `python modules/advanced/run.py all` to regenerate the seven examples or replace `all` with a two-digit module number. Run `python scripts/illustrate.py` after the complete analysis suite to redraw the figures. Module 12 also needs the genomic analysis source. Its digest comparison is real and its scheduling times are simulated.

The [lesson index](website/learning-path.qmd) links each exercise to its background, assumptions, worked results and papers. The examples teach biological interpretation using constructed tables. Each public lesson includes an [interactive experiment](website/public-data.qmd#experiments) with feedback and a reviewer question. See [what each analysis verifies](website/evidence.qmd) and [experiment with the drought thresholds](website/public/08-transcriptomics.qmd#explorer). Original sequencing files were unavailable for this build. Each module also has a [public data lab](website/public-data.qmd). The standard build uses local R datasets and frozen public extracts. Run `python modules/public/extract.py --remote` for an independent comparison against the original sources. See the [manifest](modules/public/sources.json) for attribution, accession information, reuse terms and checksums. Published totals and supplementary statistics are checked without reprocessing raw reads. See the [roadmap](docs/ROADMAP.md) for larger workflows that remain open.

## Optional browser checks and printable edition

After rendering the website, use a separate environment with Google Chrome and the Python Playwright package installed. Run `python scripts/check_reader.py` to exercise the controls on a temporary loopback server. Append `--pdf` to regenerate `output/pdf/statistics.pdf` and `output/pdf/practice.pdf`. These checks are separate from the core Python and R suite. Run `python scripts/package_course.py` to build the offline archive. The [BibTeX file](website/assets/references.bib) and [vector figure bundle](results/statistics-figures.zip) support lesson preparation.

## Project contents

- `website/`: Quarto lessons and learning-path documentation.
- `modules/`: executable teaching scripts.
- `datasets/`: small, reproducible synthetic inputs and provenance.
- `results/`: generated tables and figures.
- `scripts/`, `tests/`: run and validate examples.
- `projects/`: proposed integrative capstones.
- `profile/`: optional GitHub profile README template.
- `docs/`: roadmap, publication guide and data policy.

## Editorial principles

No fabricated analyses or scientific references. No confidential or controlled-access data. All examples must name their input source and limitations. The site's final tracks are population genetics followed by evolutionary and comparative genomics.

## Cite and contribute

See [CITATION.cff](CITATION.cff), [CONTRIBUTING.md](CONTRIBUTING.md), and [DATA_POLICY.md](docs/DATA_POLICY.md).

Original software is MIT-licensed; original teaching prose and figures are CC BY 4.0 unless otherwise marked. Third-party material retains its original terms. See [LICENSE](LICENSE) and [CONTENT-LICENSE.md](CONTENT-LICENSE.md).
