"""Run the code learners see, preserving session state within each language."""
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Walkthroughs(unittest.TestCase):
    def test_course_in_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            for folder in ("scripts", "modules"):
                shutil.copytree(ROOT / folder, Path(tmp) / folder)
            for number in range(1, 5):
                page = next((ROOT / "website/modules").glob(f"0{number}-*.qmd"))
                blocks = re.findall(r"^```(\w+)\n(.*?)^```", page.read_text(), re.M | re.S)
                commands = {"python": [sys.executable, "-"], "bash": ["bash", "-eu", "-o", "pipefail"],
                            "r": ["Rscript", "--vanilla", "-"]}
                output = ""
                self.assertTrue(blocks)
                for language in dict.fromkeys(lang for lang, _ in blocks):
                    source = "\n".join(code for lang, code in blocks if lang == language)
                    run = subprocess.run(commands[language], cwd=tmp, input=source, text=True,
                                         capture_output=True)
                    self.assertEqual(run.returncode, 0, f"{page.name}: {run.stderr}")
                    output += run.stdout
                expected = {1: ["C02 980000", "C05 870000"], 2: ["200221", "636446"],
                            3: ["1000000 10", "1400000 7", "1500000 4"],
                            4: ["418333.33", "C05 361667", "10 304166.67"]}
                for value in expected[number]:
                    self.assertIn(value, output)
