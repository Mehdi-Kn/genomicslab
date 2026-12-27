"""Build from source from frozen public inputs without using stored synthetic data, figures, tables or HTML."""
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    build = Path(tempfile.mkdtemp(prefix="genomicslab-"))
    print("Isolated build:", build, flush=True)
    for item in ("website", "scripts", "tests", "modules"):
        shutil.copytree(ROOT / item, build / item, ignore=shutil.ignore_patterns("__pycache__"))
    for item in ("index.qmd", "_quarto.yml", "curriculum.json"):
        shutil.copy2(ROOT / item, build)
    os.environ.setdefault("MPLCONFIGDIR", str(build / ".mpl"))
    python = sys.executable
    commands = [
        [python, "scripts/generate_data.py"],
        [python, "scripts/run_lessons.py", "--require-r"],
        [python, "-m", "unittest", "discover", "-s", "tests", "-v"],
        [python, "scripts/check_sources.py"],
        ["quarto", "render"],
        [python, "scripts/check_site.py"],
    ]
    for command in commands:
        subprocess.run(command, check=True, cwd=build)
    files = {str(p.relative_to(build)): digest(p) for p in sorted(build.rglob("*"))
             if p.is_file() and p.suffix in {".tsv", ".png", ".py", ".R", ".sh", ".qmd", ".yml", ".json", ".css", ".html", ".bib", ".zip"}
             and not any(part.startswith((".", "_site")) for part in p.relative_to(build).parts)}
    versions = {tool: subprocess.check_output([tool, "--version"], text=True,
                                             stderr=subprocess.STDOUT).splitlines()[0]
                for tool in ("Rscript", "bash", "quarto")}
    versions.update(python=platform.python_version(), matplotlib=matplotlib.__version__,
                    platform=platform.platform())
    manifest = build / "results/manifest.json"
    manifest.write_text(json.dumps(dict(versions=versions, sha256=files), indent=2) + "\n")
    print("Manifest:", manifest)
    for name in files:
        if name.endswith(".tsv") and (ROOT / name).read_text() != (build / name).read_text():
            sys.exit(f"Reference table differs: {name}")


if __name__ == "__main__":
    main()
