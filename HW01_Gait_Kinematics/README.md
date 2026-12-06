# Homework 01 — Gait Kinematics

Musculoskeletal Biomechanics | Sharif University of Technology

[Persian instructions](README_FA.md) · [Persian LaTeX report](report/main.tex) · [Data provenance](data/README.md) · [Course material index](materials/README.md)

> **Status:** The synthetic demonstration was executed and numerical smoke tests passed. Actual C3D trials have not been downloaded or validated. Synthetic trajectories are not experimental or clinical evidence.

## Demo preview

![Bilateral filtered joint-angle preview — synthetic demo](results/previews/overview_angles.svg)

[Sampled angle data](results/previews/angles_10hz.csv) · [Full-resolution summary metrics](results/previews/summary.csv)

## Scope

- 3D marker trajectories and real-time-scale animation.
- Pelvis, thigh, shank and foot reference frames; static calibration and relative rotation matrices.
- Intrinsic XYZ Cardan angles for bilateral hip, knee and ankle parameters.
- Angular parameter rates and second derivatives; zero-phase Butterworth filter and residual-based cutoff selection.
- Knee gait-cycle analysis, comparison with healthy-gait literature and model limitations.

## Run locally

```bash
cd HW01_Gait_Kinematics
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/test_pipeline.py
python src/make_demo.py
python src/analyze.py --mode demo
```

On Windows use `.venv\Scripts\Activate.ps1`. Install FFmpeg for MP4; otherwise the animation writer uses GIF. To skip animation use `--no-animation`.

The complete generated output is in `results/demo/`: 33 PNG plots, animation, CSV tables, rotation matrices, and LaTeX values. Raw synthetic CSV files are generated in `data/demo/`.

## Experimental data

```bash
python src/get_data.py --download
python src/analyze.py --mode real --walk data/raw/WALK.c3d --static data/raw/STATIC.c3d
```

The example filenames must be replaced with actual matched walking/static trials. See [data provenance](data/README.md) and [Persian instructions](README_FA.md) for archive extraction, labels and validation. Experimental outputs are written separately to `results/real/`.

## Report

The expanded Persian report follows the supplied homework template, includes all 33 figures, and uses B Nazanin and Times New Roman (Amiri/Tinos fallback). See the [report build guide](report/README.md). After generating results, run `xelatex -halt-on-error main.tex` twice from `report/`. The report reads figures and values from `../results/demo/`. The GitHub Actions workflow also attempts a PDF build using fallback fonts.

## References

- Van der Zee, Mundinger & Kuo (2022), [Scientific Data](https://doi.org/10.1038/s41597-022-01817-1), [raw dataset](https://doi.org/10.6084/m9.figshare.19718500).
- Fukuchi, Fukuchi & Duarte (2018), [PeerJ](https://doi.org/10.7717/peerj.4640).
- Winter (2009), Biomechanics and Motor Control of Human Movement, 4th ed.
- Farzam Farahmand, Musculoskeletal Biomechanics lecture notes.
- ChatGPT assistance in research, coding and report drafting; student verification of the final analysis is required.
