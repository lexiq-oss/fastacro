#!/usr/bin/env bash
# Checks that a comparison with acro cannot make. Usage: tests/behaviour.sh
set -u
root=$(cd "$(dirname "$0")/.." && pwd); tmp=$(mktemp -d); cd "$tmp" || exit 1
export TEXINPUTS="$root:"; bad=0
tex() { pdflatex -interaction=nonstopmode "$1" </dev/null > out.txt 2>&1; pdftotext -layout "${1%.tex}.pdf" text.txt 2>/dev/null; }
ok() { if eval "$2"; then echo "ok    $1"; else echo "FAIL  $1"; bad=1; fi; }
decl='\DeclareAcronym{nasa}{short=NASA,long=National Aeronautics,index={space!NASA}}\DeclareAcronym{ufo}{short=UFO,long=flying object}'

# switching from acro: the old aux file must not matter
if kpsewhich acro.sty > /dev/null; then
  printf '%s\n' "\\documentclass{article}\\usepackage{acro}$decl\\begin{document}\\ac{nasa} \\ac{nasa}\\printacronyms\\end{document}" > s.tex
  tex s.tex; tex s.tex; sed -i.bak 's/{acro}/{fastacro}/' s.tex; tex s.tex
  ok "first run after switching from acro has no errors" '! grep -q "^!" out.txt'
fi

# running heads, contents and bookmarks
printf '%s\n' "\\documentclass{book}\\usepackage{hyperref}\\usepackage{fastacro}\\pagestyle{headings}$decl\\begin{document}\\tableofcontents\\chapter{The \\ac{nasa} story}\\ac{nasa}\\newpage x\\newpage y\\newpage z\\end{document}" > h.tex
tex h.tex; tex h.tex; tex h.tex
ok "acronym in an uppercase running head" '! grep -q "^!" out.txt && grep -q "THE NASA STORY" text.txt'
ok "the contents do not use up the first use" 'grep -q "The National Aeronautics (NASA)" text.txt'
ok "bookmark holds the short form" 'grep -aq "The NASA story\|T.*h.*e.*N.*A.*S.*A" h.out'

# \includeonly keeps the data of the chapters that are left out
printf '%s\n' '\chapter{A}\ac{nasa}' > ca.tex; printf '%s\n' '\chapter{B}\ac{ufo}' > cb.tex
inc() { printf '%s\n' "\\documentclass{book}\\usepackage{fastacro}\\acsetup{pages/display=all}$1$decl\\begin{document}\\include{ca}\\include{cb}\\printacronyms\\end{document}" > i.tex; }
inc ""; tex i.tex; tex i.tex; inc "\\includeonly{cb}"; tex i.tex; tex i.tex
ok "\\includeonly keeps the full list" 'grep -q "^ *NASA National.* 1$" text.txt && grep -q "^ *UFO flying.* 3$" text.txt'

# two runs are enough, and the second one says so
printf '%s\n' "\\documentclass{article}\\usepackage{fastacro}$decl\\begin{document}\\ac{nasa}\\printacronyms\\end{document}" > c.tex
rm -f c.aux; tex c.tex; ok "first run asks for another" 'grep -q "Run LaTeX again" out.txt'
tex c.tex; ok "second run is final" '! grep -q "Run LaTeX again" out.txt && grep -q "NASA National" text.txt'

# mistakes give one clear error
printf '%s\n' "\\documentclass{article}\\usepackage{fastacro}$decl\\begin{document}\\ac{nope} text\\end{document}" > u.tex
tex u.tex; ok "unknown id: one error, text goes on" '[ "$(grep -c "^!" out.txt)" = 1 ] && grep -q "nope.*is not defined" out.txt && grep -q "text" text.txt'
printf '%s\n' "\\documentclass{article}\\usepackage{fastacro}$decl\\DeclareAcronym{ufo}{short=a,long=b}\\DeclareAcronym{q}{short=Q}\\DeclareAcronym{r}{short=R,long=r,lnog=s}\\begin{document}x\\end{document}" > d.tex
tex d.tex; ok "duplicate, missing and misspelled are reported" '[ "$(grep -c "^!" out.txt)" = 3 ]'

# index, bookmark text, case
printf '%s\n' "\\documentclass{article}\\usepackage{fastacro,makeidx}\\makeindex\\acsetup{index/use,case-sensitive=false}$decl\\begin{document}\\ac{nasa} \\Ac{UFO} \\acsimple{Long-short}{ufo}\\end{document}" > x.tex
tex x.tex; ok "index entries" 'grep -q "UFO@{UFO}" x.idx && [ "$(wc -l < x.idx)" -eq 1 ]'
ok "ids can ignore case, \\acsimple" '! grep -q "^!" out.txt && grep -q "Flying object (UFO) Flying object (UFO)" text.txt'

# nested acronyms and package options
printf '%s\n' "\\documentclass{article}\\usepackage[first-style=short-long]{fastacro}\\DeclareAcronym{a}{short=AA,long=alpha \\ac{b}}\\DeclareAcronym{b}{short=BB,long=beta}\\begin{document}\\ac{a}. \\ac{a}, \\ac{b}\\end{document}" > n.tex
tex n.tex; ok "nested acronyms, options at load time" '! grep -q "^!" out.txt && grep -q "AA (alpha BB (beta)). AA, BB" text.txt'
printf '%s\n' "\\documentclass{article}\\usepackage[version=3]{fastacro}[=v3]$decl\\begin{document}\\acshow{ufo}\\ac{ufo}\\end{document}" > v.tex
tex v.tex; ok "release and version options of acro" '! grep -q "^!" out.txt'
printf '%s\n' "\\documentclass{article}\\usepackage{acro}\\usepackage{fastacro}\\begin{document}x\\end{document}" > z.tex
[ -f s.tex ] && { tex z.tex; ok "loading acro as well is an error" 'grep -q "is loaded as well" out.txt'; }
# the template and command from the manual
cat > m.tex <<'T'
\documentclass{article}\usepackage{fastacro}
\NewAcroTemplate{dash}{%
  \acroiffirstTF
    {\acrowrite{short}, \acrowrite{long}}
    {\acrowrite{short}}%
}
\acsetup{first-style = dash}
\DeclareAcroEnding{possessive}{'s}{'s}
\NewAcroCommand\acg{m}{\acropossessive\UseAcroTemplate{first}{#1}}
\DeclareAcronym{ufo}{short=UFO,long=flying object}
\begin{document}\ac{ufo}. \acg{ufo} light. \fastacrocredit\end{document}
T
tex m.tex; ok "own templates and endings" '! grep -q "^!" out.txt && grep -q "UFO, flying object. UFO.*s light. Acronyms typeset" text.txt'
rm -rf "$tmp"; exit $bad
