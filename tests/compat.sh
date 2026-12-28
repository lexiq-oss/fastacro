#!/usr/bin/env bash
# Build every document with acro and with fastacro and compare the pages pixel
# by pixel. Usage: tests/compat.sh [file.tex ...]
set -u
root=$(cd "$(dirname "$0")/.." && pwd); out=${OUT:-$(mktemp -d)}; engine=${ENGINE:-pdflatex}
export TEXINPUTS="$root:"
[ $# -gt 0 ] || set -- "$root"/tests/compat/*.tex
bad=0
build() { # package, source
  d=$out/$(basename "$2" .tex)/$1; rm -rf "$d"; mkdir -p "$d"
  sed -E "/^ *\\\\usepackage/s/\{acro([,}])/{$1\1/" "$2" > "$d/t.tex"
  (cd "$d" && for _ in 1 2 3 4; do $engine -interaction=nonstopmode t.tex > run.txt 2>&1; done
   grep -a -c '^!' run.txt > errors.txt
   pdftoppm -r 90 -gray t.pdf p 2>/dev/null; cat p-*.pgm 2>/dev/null | md5sum > sum.txt; pdftotext -layout t.pdf t.txt 2>/dev/null)
}
for f; do
  build acro "$f" & build fastacro "$f" & wait
  n=$(basename "$f" .tex); a=$out/$n/acro; b=$out/$n/fastacro
  e="$(cat "$a/errors.txt")/$(cat "$b/errors.txt")"
  if cmp -s "$a/sum.txt" "$b/sum.txt" && [ "$(cat "$b/errors.txt")" = 0 ]; then echo "same     $n (errors $e)"
  else echo "DIFFERS  $n (errors $e)"; bad=1; diff "$a/t.txt" "$b/t.txt" | head -${LINES_SHOWN:-12}; fi
done
echo "output in $out"; exit $bad
