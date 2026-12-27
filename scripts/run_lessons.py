#!/usr/bin/env python3
"""Execute implemented lessons; fail explicitly when required R is unavailable."""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--require-r", action="store_true")
args = parser.parse_args()

def run(*command):
    print("+", " ".join(map(str, command)), flush=True)
    subprocess.run(command, cwd=ROOT, check=True)

run("bash", "modules/01_linux_and_bash/run.sh")
if shutil.which("Rscript"):
    run("Rscript", "--vanilla", "modules/02_r_for_biology/run.R")
elif args.require_r:
    sys.exit("Rscript unavailable: install R or omit --require-r for a partial run")
else:
    print("SKIPPED R lesson: Rscript unavailable", flush=True)
run(sys.executable, "modules/03_python_for_biology/run.py")
run(sys.executable, "modules/04_biological_statistics/run.py")
for lesson in ("05", "06", "07"):
    run(sys.executable, "modules/genomics/run.py", lesson)
run(sys.executable, "modules/advanced/run.py", "all")
run(sys.executable, "scripts/illustrate.py")

if shutil.which("Rscript"):
    run("Rscript", "--vanilla", "modules/04_biological_statistics/case.R")
    run(sys.executable, "modules/04_biological_statistics/case.py")
    run(sys.executable, "modules/04_biological_statistics/atlas.py")
    run(sys.executable, "modules/public/run.py")
    run(sys.executable, "modules/public/sensitivity.py")
    run(sys.executable, "modules/public/reasoning.py")
else:
    print("SKIPPED PlantGrowth, statistics atlas and public track: Rscript unavailable")

run(sys.executable, "modules/practice/run.py", "all")
run(sys.executable, "modules/practice/figures.py")
