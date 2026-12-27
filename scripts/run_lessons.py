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
