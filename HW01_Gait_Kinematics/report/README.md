# Persian homework report

`main.tex` uses the supplied `HomeWorkTemplate.sty`. Generate measured observations and figures with the [homework instructions](../README.md), then run these commands from this directory.

```bash
xelatex -interaction=nonstopmode -halt-on-error main.tex
xelatex -interaction=nonstopmode -halt-on-error main.tex
```

The report reads `../results/real/` and writes `main.pdf`. XeLaTeX, xepersian, and supporting LaTeX packages are required. The report uses B Nazanin and Times New Roman when installed, with Amiri and Tinos as fallbacks.

To include a student number locally, create an ignored `student.tex` next to `main.tex` with `\newcommand{\StudentID}{\lr{YOUR-STUDENT-NUMBER}}`. Place the university logo at `report/assets/Sharif_logo.png` to populate the top header. The template uses a university name if the image is absent.

For the CI fixture, generate synthetic results in `../results/demo/` and compile twice with the explicit directory override.

```bash
xelatex -jobname=demo_report -halt-on-error '\def\ResultDir{../results/demo}\input{main.tex}'
```
