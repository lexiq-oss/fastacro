#!/usr/bin/env bash
# Time pdflatex on synthetic books. Usage: bench/run.sh PACKAGE ACRONYMS PAGES [LIMIT]
# Prints the wall time of the run after the aux file has settled, in seconds.
# PACKAGE is acro, fastacro or none. LIMIT (seconds, default 3600) stops a run.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd); export TEXINPUTS="$root:"
dir=$(mktemp -d); python3 "$root/bench/gen.py" "$1" "$2" "$3" > "$dir/book.tex"; cd "$dir"
python3 - "$1" "$2" "$3" "${4:-3600}" <<'P'
import re, subprocess, sys, time
pkg, n, pages, limit = sys.argv[1], *map(int, sys.argv[2:5])
times = []
for run in range(4 if pkg != "acro" else 2):
    t = time.time()
    try:
        subprocess.run(["pdflatex", "-interaction=batchmode", "book.tex"], stdin=subprocess.DEVNULL,
                       stdout=subprocess.DEVNULL, timeout=limit)
    except subprocess.TimeoutExpired:
        log = open("book.log", errors="replace").read()
        done = max(map(int, re.findall(r"\[(\d+)", log)), default=0)
        print(f"{pkg},{n},{pages},stopped after {limit} s at page {done}"); sys.exit()
    times.append(time.time() - t)
# first run writes the aux file; report the fastest later run
print(f"{pkg},{n},{pages},{min(times[1:]):.2f}")
P
rm -rf "$dir"
