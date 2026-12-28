#!/usr/bin/env python3
"""Put the website together. Usage: python3 site/build.py OUTPUT_DIR"""
import hashlib, html, json, pathlib, re, shutil, sys

site = pathlib.Path(__file__).resolve().parent
root, out = site.parent, pathlib.Path(sys.argv[1])
shutil.rmtree(out, ignore_errors=True)
shutil.copytree(site, out, ignore=shutil.ignore_patterns("*.py", "code.json", "icons", ".DS_Store"))
shutil.copy(root / "fastacro.sty", out)
shutil.copy(root / "doc" / "fastacro-doc.pdf", out)
shutil.copy(site / "icons" / "LICENSE", out / "icons-license.txt")
(out / ".nojekyll").touch()
(out / "CNAME").write_text("fastacro.lexiq.app\n")


def colour(code):
    """Mark commands, and mark the acronym calls in the text more strongly."""
    code = html.escape(code, quote=False)
    code = re.sub(r"\\(?:[AI]?i?ac|Iac|iac|Ac|ac)p?\{\w+\}", lambda m: f'<span class="a">{m[0]}</span>', code)
    return re.sub(r'(?<!class="a">)\\[A-Za-z]+', lambda m: f'<span class="c">{m[0]}</span>', code)


def icon(match):
    """Put a Lucide icon into the page."""
    svg = (site / "icons" / f"{match[1]}.svg").read_text()
    shapes = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S)[1]
    return f'<svg class="icon {match[1]}" viewBox="0 0 24 24" aria-hidden="true">{" ".join(shapes.split())}</svg>'


page = re.sub(r"\{\{icon:([\w-]+)\}\}", icon, (out / "index.html").read_text())
for name, code in json.loads((site / "examples" / "code.json").read_text()).items():
    page = page.replace("{{%s}}" % name, colour(code))
# Change the address with the content, so caches never mix old and new files
for name in ("style.css", "script.js", "social.png"):
    page = page.replace(name, f"{name}?v={hashlib.sha256((out / name).read_bytes()).hexdigest()[:8]}")
assert "{{" not in page
(out / "index.html").write_text(page)
