#!/usr/bin/env python3
"""Generate a synthetic book: gen.py PACKAGE ACRONYMS PAGES > book.tex

PACKAGE is a LaTeX package name, or "none" for the same text with no acronym package.
Every page has three paragraphs and ten acronym calls.
"""
import random, sys

pkg, n, pages = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
rnd = random.Random(42)
words = ("signal model system network value process analysis method result data "
         "measure control response field theory sample structure energy state "
         "pattern function design study region layer source group rate").split()

def ident(i):
    s = ""
    for _ in range(4):
        s = chr(97 + i % 26) + s
        i //= 26
    return s

def fill(k):
    return " ".join(rnd.choice(words) for _ in range(k))

out = [r"\documentclass[11pt]{book}"]
if pkg != "none":
    out.append(r"\usepackage{%s}" % pkg)
    for i in range(n):
        a = ident(i)
        out.append(r"\DeclareAcronym{%s}{short=%s, long=%s %s}" % (a, a.upper(), a, fill(2)))
out.append(r"\begin{document}")
k = 0
for p in range(pages):
    if p % 25 == 0:
        out.append(r"\chapter{%s}" % fill(3).capitalize())
    for _ in range(3):
        parts = []
        for _ in range(4 if _ == 0 else 3):
            # first walk through every acronym once, then pick at random
            i = k if k < n else rnd.randrange(max(n, 1))
            k += 1
            a = ident(i)
            cmd = rnd.choice(["ac", "ac", "ac", "acp", "acs", "acl"])
            parts.append(fill(28))
            parts.append(a.upper() if pkg == "none" else r"\%s{%s}" % (cmd, a))
        out.append(" ".join(parts) + ".\n")
    out.append(r"\newpage")
if pkg != "none":
    out.append(r"\printacronyms")
out.append(r"\end{document}")
print("\n".join(out))
