#!/usr/bin/env python3
"""Typeset the examples on the website. Usage: python3 site/examples/build.py

Writes one SVG per example. Needs pdflatex, pdfcrop and poppler.
"""
import json, os, pathlib, re, subprocess, tempfile

here = pathlib.Path(__file__).resolve().parent
env = dict(os.environ, TEXINPUTS=f"{here.parent.parent}:")

EXAMPLES = [
    dict(id="first", code=r"""\DeclareAcronym{mri}{
  short = MRI ,
  long = magnetic resonance imaging
}

We used \ac{mri} at both sites. The
\ac{mri} data took a week to clean."""),
    dict(id="plural", code=r"""\DeclareAcronym{mp}{
  short = MP ,
  long = Member of Parliament ,
  long-plural-form = Members of Parliament ,
  short-indefinite = an
}

\Acp{mp} vote on Monday.
\Iac{mp} may abstain, but most
\acp{mp} do not."""),
    dict(id="cite", code=r"""\acsetup{cite/group = true}
\DeclareAcronym{ode}{
  short = ODE ,
  long = ordinary differential equation ,
  cite = {[ch.~2]{hairer}}
}

Each \ac{ode} has one solution. We solve
the \ac{ode} with a fixed step.""", after=r"""\begin{thebibliography}{9}\bibitem{hairer}
E.~Hairer et al. \emph{Solving Ordinary Differential Equations~I}.\end{thebibliography}"""),
    dict(id="footnote", code=r"""\acsetup{first-style = footnote}
\DeclareAcronym{lidar}{
  short = LiDAR ,
  long = light detection and ranging
}

The car carries two \ac{lidar} units.
Each \ac{lidar} unit scans the road."""),
    dict(id="list", code=r"""\acsetup{pages/display = all}
\DeclareAcronym{gpu}{
  short = GPU ,
  long = graphics processing unit
}
\DeclareAcronym{cnn}{
  short = CNN ,
  long = convolutional network
}
\DeclareAcronym{api}{
  short = API ,
  long = application interface
}

\ac{gpu} \ac{cnn} \newpage \ac{cnn} \ac{api}
\printacronyms"""),
]


def run(*cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL, capture_output=True,
                          text=True, errors="replace").stdout


for ex in EXAMPLES:
    pre, body = ex["code"].split("\n\n", 1)
    with tempfile.TemporaryDirectory() as d:
        pathlib.Path(d, "t.tex").write_text("\n".join([
            r"\documentclass{article}\usepackage[T1]{fontenc}\usepackage{lmodern,microtype}",
            r"\usepackage[paperwidth=10.4cm,paperheight=9cm,margin=1.2cm]{geometry}",
            r"\pagestyle{empty}\setlength\parindent{0pt}\raggedbottom",
            r"\usepackage{fastacro}", pre, r"\begin{document}",
            body.replace(r"\printacronyms", r"\newpage\printacronyms"),
            ex.get("after", ""), r"\end{document}"]))
        for _ in range(3):
            out = run("pdflatex", "-interaction=nonstopmode", "t.tex", cwd=d)
        assert "\n!" not in out, out[-2000:]
        # show the last page, which is the only one except for the list
        n = re.search(r"Pages:\s+(\d+)", run("pdfinfo", "t.pdf", cwd=d)).group(1)
        run("pdfseparate", "-f", n, "-l", n, "t.pdf", "last.pdf", cwd=d)
        run("pdfcrop", "last.pdf", "c.pdf", cwd=d)
        run("pdftocairo", "-svg", "c.pdf", str(here.parent / "assets" / f"{ex['id']}.svg"), cwd=d)
(here / "code.json").write_text(json.dumps({ex["id"]: ex["code"] for ex in EXAMPLES}, indent=1) + "\n")
