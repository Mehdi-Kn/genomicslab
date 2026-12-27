"""Bundle a validated Quarto build and study edition for local reading."""
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"
PDF = ROOT / "output/pdf/statistics.pdf"
PRACTICE = ROOT / "output/pdf/practice.pdf"
DEST = ROOT / "output/GenomicsLab-study.zip"
INTRO = """GENOMICSLAB  |  Study edition

Open index.html to begin. Keep all folders together. The statistics workbook
is statistics.pdf. The practice book is practice.pdf with questions on pages
1 to 14 and worked answers on pages 15 to 28. Its figures are available as editable SVG and PDF files in
results/statistics-figures.zip. The bibliography is website/assets/references.bib.

For saved progress and full site search, open a terminal in the folder
containing index.html and run

    python3 -m http.server 8765 --bind 127.0.0.1

Visit http://127.0.0.1:8765/ in your browser. Stop with Ctrl+C.
Progress remains in that browser for this site address.

This is a reading copy. Use the complete GenomicsLab repository for building,
testing and editing the course. Linked papers require internet access.
Each synthetic lesson has a companion at website/public-data.html using public data.
Original material and third-party tools retain their respective licenses.
"""


def main():
    if not (SITE / "index.html").is_file() or not PDF.exists() or not PRACTICE.exists():
        raise SystemExit("Render Quarto and run scripts/check_reader.py --pdf first.")
    with zipfile.ZipFile(DEST, "w", compression=zipfile.ZIP_DEFLATED) as out:
        out.writestr("GenomicsLab/START-HERE.txt", INTRO)
        for item in (PDF, PRACTICE, ROOT/"LICENSE", ROOT/"CONTENT-LICENSE.md"):
            out.write(item, "GenomicsLab/"+item.name)
        for path in sorted(SITE.rglob("*")):
            rel = path.relative_to(SITE)
            if path.is_symlink() or not path.is_file() or any(s.startswith(".") for s in rel.parts):
                continue
            out.write(path, "GenomicsLab/"+rel.as_posix())
    with zipfile.ZipFile(DEST) as archive:
        assert archive.testzip() is None
        assert "GenomicsLab/website/stats-plants.html" in archive.namelist()
    print(DEST)


if __name__ == "__main__":
    main()
