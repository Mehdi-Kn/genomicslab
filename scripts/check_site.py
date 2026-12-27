#!/usr/bin/env python3
"""Check that Quarto emitted every module, resources, and working local links."""
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit
ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/"_site"

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
    def handle_starttag(self, tag, attrs):
        for name,value in attrs:
            if name in ("href","src") and value:
                self.links.append(value)

assert (SITE/"index.html").is_file(), "Site was not rendered"
for x in json.loads((ROOT/"curriculum.json").read_text()):
    assert (SITE/f"website/modules/{x['id']}-{x['slug']}.html").is_file(), x["slug"]
    assert (SITE/Path(x["practice"]).with_suffix(".html")).is_file(), x["practice"]
    assert (SITE/Path(x["public"]).with_suffix(".html")).is_file(), x["public"]
errors=[]
for page in SITE.rglob("*.html"):
    parser=Links()
    parser.feed(page.read_text(errors="replace"))
    for value in parser.links:
        u=urlsplit(value)
        if u.scheme or u.netloc or not u.path:
            continue
        path=unquote(u.path)
        if path.startswith("/"):
            continue  # base-path handling requires live Pages URL
        resolved=(page.parent/path).resolve()
        if not resolved.is_relative_to(SITE.resolve()) or not resolved.exists():
            errors.append(f"{page.relative_to(SITE)}: {value}")
if errors:
    raise SystemExit("\n".join(errors))
print("Rendered modules and relative links validated.")

class Figures(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag == "img":
            fields = dict(attrs)
            if "results/figures/" in fields.get("src", "") and not fields.get("alt", "").strip():
                raise ValueError(f"Missing figure description: {fields['src']}")


for page in SITE.rglob("*.html"):
    Figures().feed(page.read_text())
print("Teaching figure descriptions validated.")
