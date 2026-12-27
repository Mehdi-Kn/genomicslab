# Contributing

Open an issue proposing a focused change, then use a feature branch and a pull request. Start new lesson work by reading AGENTS.md and following the module completion checklist in docs/ROADMAP.md.

Regenerate inputs, run lessons and tests, and render the site before requesting review. Include actual execution evidence, data attribution, interpretation and limitations. Indicate any tools unavailable on your platform.

Contributors must have the right to share submitted material and agree to the applicable code or teaching content license. Never submit sensitive research data. Report errors precisely: expected behavior, observed behavior, software versions and a minimal reproducible example.

## Review routes

For a biological or statistical issue, follow the [scientific correction guide](docs/CORRECTIONS.md). For a confusing step, use the learner issue template. New lessons should offer a browser-only starting point, a reproducible worked example, an explanation of the biological unit and a critical exercise with a solution. The [statistics chapter](website/modules/04-statistics.qmd) demonstrates this structure.

Run `python scripts/reproduce.py` before review. After rendering in the checkout, install the optional dependencies from `environments/reader.txt` in an isolated environment with Chrome. Use `python scripts/check_reader.py --pdf` and `python scripts/package_course.py` to rebuild the workbook and reading bundle.
