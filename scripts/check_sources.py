#!/usr/bin/env python3
"""Check curriculum sequence and local source links (external links excluded)."""
import json
import re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
m=json.loads((ROOT/"curriculum.json").read_text())
assert [x["id"] for x in m] == [f"{i:02}" for i in range(1,15)]
assert [x["slug"] for x in m[-2:]] == ["population-genetics", "evolution"]
for x in m:
    p = ROOT/"website/modules"/f"{x['id']}-{x['slug']}.qmd"
    assert p.exists(), p
    assert (ROOT/x["practice"]).is_file(), x["id"]
    assert (ROOT/x["public"]).is_file(), x["public"]
    if x["status"]=="planned":
        assert "Planned module" in p.read_text(), p
for p in [ROOT/"index.qmd", *ROOT.glob("website/**/*.qmd")]:
    for target in re.findall(r"\]\(([^)]+)\)", p.read_text()):
        if target.startswith(("https://", "http://", "#", "mailto:")):
            continue
        target=target.split("#",1)[0]
        assert (p.parent/target).exists(), f"{p.relative_to(ROOT)}: missing {target}"
print("Curriculum order and all local QMD links validated.")
