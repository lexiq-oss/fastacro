#!/usr/bin/env python3
"""Put the website together. Usage: python3 site/build.py OUTPUT_DIR"""
import hashlib, html, json, pathlib, re, shutil, sys

site = pathlib.Path(__file__).resolve().parent
root, out = site.parent, pathlib.Path(sys.argv[1])
shutil.rmtree(out, ignore_errors=True)
shutil.copytree(site, out, ignore=shutil.ignore_patterns("*.py", "code.json", "icons", "examples", ".DS_Store"))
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
    if match[1] == "github":  # a logo from Simple Icons, filled instead of drawn with lines
        path = re.search(r"<path[^>]*/>", svg)[0]
        return f'<svg class="i os" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">{path}</svg>'
    return f'<svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{" ".join(shapes.split())}</svg>'


examples = json.loads((site / "examples" / "code.json").read_text())
for file in ("index.html", "404.html"):
    page = re.sub(r"\{\{icon:([\w-]+)\}\}", icon, (out / file).read_text())
    for name, code in examples.items():
        lines = "".join(f'<span class="ln">{line}\n</span>' for line in colour(code).split("\n"))
        page = page.replace("{{%s}}" % name, lines)
    # Change the address with the content, so caches never mix old and new files
    for name in ("/style.css", "/fastacro.css", "/script.js", "/social.png"):
        page = page.replace(name, f"{name}?v={hashlib.sha256((out / name[1:]).read_bytes()).hexdigest()[:8]}")
    assert "{{" not in page
    (out / file).write_text(page)
