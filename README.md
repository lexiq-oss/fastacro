<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/lexiq-oss/.github/main/profile/assets/lockup-on-dark.svg">
  <img src="https://raw.githubusercontent.com/lexiq-oss/.github/main/profile/assets/lockup.svg" width="360" alt="lexiq-oss">
</picture>

# fastacro

Fast acronyms for LaTeX, with the interface of [acro](https://ctan.org/pkg/acro).

```diff
-\usepackage{acro}
+\usepackage{fastacro}
```

That is the only change you need to make. `\DeclareAcronym`, `\ac`, `\acp`, `\printacronyms`, `\acsetup` and acro's templates keep working, and the pages come out the same.

Website: [fastacro.lexiq.app](https://fastacro.lexiq.app). Manual: [doc/fastacro-doc.pdf](doc/fastacro-doc.pdf).

## Speed

Seconds for one pdfLaTeX run on an Apple M4 Pro with TeX Live 2026. The test documents have ten acronym calls on every page.

| Document | acro 3.8 | fastacro | no acronym package |
| --- | ---: | ---: | ---: |
| 30 pages, 25 acronyms | 4.6 | 0.6 | 0.5 |
| 30 pages, 100 acronyms | 17.1 | 0.7 | 0.5 |
| 30 pages, 500 acronyms | 1039 (first run) | 0.8 | 0.5 |
| 300 pages, 500 acronyms | stopped after 30 min | 2.2 | 1.4 |
| 500 pages, 1000 acronyms | not run | 3.6 | 2.1 |

Measure it on your machine with `bench/run.sh fastacro 500 300`.

acro searches and de-duplicates a list every time it sets a property. fastacro looks every value up directly, so the time per call does not depend on how many acronyms you have.

## Install

Download [`fastacro.sty`](https://raw.githubusercontent.com/lexiq-oss/fastacro/main/fastacro.sty) and put it next to your document. On Overleaf, upload it to the project.

To install it for all documents:

```sh
mkdir -p "$(kpsewhich -var-value TEXMFHOME)/tex/latex/fastacro"
cp fastacro.sty "$(kpsewhich -var-value TEXMFHOME)/tex/latex/fastacro/"
```

You need LaTeX from June 2022 or later. pdfLaTeX, XeLaTeX and LuaLaTeX all work.

## Use

```latex
\usepackage{fastacro}
\DeclareAcronym{gpu}{short = GPU, long = graphics processing unit}

\begin{document}
Two \acp{gpu}.      % Two graphics processing units (GPUs).
One \ac{gpu}.       % One GPU.
\printacronyms
\end{document}
```

See [examples/example.tex](examples/example.tex) for links and page numbers.

## Compatibility

`tests/compat.sh` builds 20 documents with acro and with fastacro and compares the pages pixel by pixel. All of them match. Eleven of the 13 examples that ship with acro match too. The other two stop with errors in acro 3.8 and build in fastacro.

fastacro differs from acro in a few places on purpose, for example in its first run and with `\acbarrier` in the middle of a page. The manual lists them. The acro version 2 interface and acro's internal `\acro_...:n` functions are not included.

Found a document that comes out different? Please [open an issue](https://github.com/lexiq-oss/fastacro/issues) with a small example.

## License

[Lexiq Attribution License 1.0](LICENSE). In short:

- Personal, academic and research use is free, with no credit needed.
- Professional use is free too. Credit fastacro by Lexiq once, where readers can find it. `\fastacrocredit` prints a line for that.
- If you reuse the code, keep the license and credit fastacro by Lexiq with a link.

The license covers the code and documentation. The Lexiq name and logos are not included.

fastacro is an independent implementation and is not affiliated with acro. Thanks to Clemens Niederberger, who designed the interface it follows.
