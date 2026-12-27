# GenomicsLab

**From biological questions to reproducible computational research.**

An open, project-based curriculum spanning Linux, R, Python, statistics, sequencing, multi-omics, and advanced genomics. Every completed practical lesson is built around a biological question, reproducible inputs, executable analysis, and careful interpretation.

> **Development status:** v0.1 foundation. Four foundational practicals are implemented and verified in GitHub Actions, including R. Advanced tracks are transparent roadmaps, not finished courses.

## Start here

1. Read the [learning path](website/learning-path.qmd).
2. Set up the environment using [the installation guide](website/setup.qmd).
3. Begin with [Linux and Bash](website/modules/01-linux.qmd).
4. Continue through R, Python and statistics before choosing an omics track.

## Reproduce the foundation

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
