# Musculoskeletal Biomechanics

Course projects and computational assignments in musculoskeletal biomechanics, Mechanical Engineering, Sharif University of Technology.

## Assignments

| Assignment | Topic | Implementation | Status |
| --- | --- | --- | --- |
| [HW01](HW01_Gait_Kinematics/) | Gait kinematics and motion capture | Python, NumPy, SciPy, Matplotlib, LaTeX | Synthetic demo tested; experimental C3D validation pending |

## HW01 — Gait kinematics

![Synthetic gait preview](HW01_Gait_Kinematics/results/previews/overview_angles.svg)

[Project documentation](HW01_Gait_Kinematics/README.md) · [Persian guide](HW01_Gait_Kinematics/README_FA.md) · [Expanded Persian LaTeX report](HW01_Gait_Kinematics/report/main.tex) · [Report build guide](HW01_Gait_Kinematics/report/README.md) · [GitHub Actions](https://github.com/MRahmaniT/Musculoskeletal_Biomechanics/actions)

### Quick start

```bash
git clone https://github.com/MRahmaniT/Musculoskeletal_Biomechanics.git
cd Musculoskeletal_Biomechanics/HW01_Gait_Kinematics
python -m pip install -r requirements.txt
python src/test_pipeline.py
python src/make_demo.py
python src/analyze.py --mode demo
```

The reproducible demo workflow generates raw synthetic CSVs, all figures, tables and animation as GitHub Actions artifacts. The repository includes a compact preview and summary. Measured experimental data must be obtained from the cited public dataset; lecture PDFs remain local to the course.

## Repository workflow

- `main`: reviewed project snapshots.
- `development`: implementation, validation and documentation before merging.

Synthetic data and numerical examples are explicitly identified throughout. The code and report are educational, not diagnostic tools.
