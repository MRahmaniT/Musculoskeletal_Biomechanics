# Persian homework report

The expanded Persian report in [main.tex](main.tex) uses the supplied [HomeWorkTemplate.sty](HomeWorkTemplate.sty), preserves the original five-question organization, and uses the new brief/complete result format. Report figures are read from `results/<mode>/figures/brief/`; selected complete annotated figures are included for quality control.

## Build locally

From the repository root:

```bash
cd HW01_Gait_Kinematics
python -m pip install -r requirements.txt
python src/make_demo.py
python src/analyze.py --mode demo --no-animation
cd report
xelatex -halt-on-error main.tex
xelatex -halt-on-error main.tex
```

The resulting file is `report/main.pdf`. Install XeLaTeX, xepersian, and the usual LaTeX packages. The requested fonts are **B Nazanin** for Persian and **Times New Roman** for Latin text. If unavailable, Amiri and Tinos are used respectively; DejaVu Sans Mono is used for code. The optional newtxmath package provides Times-style mathematics.

To keep the public repository free of student identifiers, create an untracked `student.tex` next to main.tex containing your own identifier, for example:

```latex
\newcommand{\StudentID}{YOUR-STUDENT-NUMBER}

```

Place the original university logo in `report/assets/Sharif_logo.png` locally if desired; the header otherwise displays the university name. No font files or instructor-supplied logo assets are redistributed.

The report references generated `../results/demo/` tables and the brief/complete figure directories. For verified experimental results, run `src/validate_c3d_pair.py` on a matched walking/static pair, re-run the real-mode analysis, and build from report/ with the following override:

```bash
xelatex -jobname=real_report '\def\ResultDir{../results/real}\input{main.tex}'
xelatex -jobname=real_report '\def\ResultDir{../results/real}\input{main.tex}'

```

The synthetic report is not evidence from human measurements; the real C3D pipeline and clinical interpretation require separate validation.

## راهنمای فارسی

ابتدا داده مصنوعی و نمودارها را مطابق راهنمای پروژه تولید کنید. سپس در پوشه report دو بار دستور XeLaTeX را اجرا کنید. در صورت نصب فونت‌های اصلی، از B Nazanin و Times New Roman استفاده می‌شود؛ در غیر این صورت فونت‌های Amiri و Tinos جایگزین می‌شوند. شماره دانشجویی را در فایل محلی student.tex و لوگو را در مسیر assets/Sharif_logo.png قرار دهید. خروجی نمونه مصنوعی است و نتیجه تجربی محسوب نمی‌شود.
