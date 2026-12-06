# Homework 01 — Gait Kinematics

Musculoskeletal Biomechanics | Sharif University of Technology

[Persian instructions](README_FA.md) · [Persian LaTeX report](report/main.tex) · [Data provenance](data/README.md) · [Course material index](materials/README.md)

> The report analyzes measured human motion capture from Van der Zee et al. (2022), participant P1, treadmill trial 20 at 1.25 m/s, with matching static calibration. The five-second window contains 601 marker frames and required no interpolation.

## Synthetic test preview

![Bilateral filtered joint-angle preview — synthetic demo](results/previews/overview_angles.svg)

[Sampled angle data](results/previews/angles_10hz.csv) · [Full-resolution summary metrics](results/previews/summary.csv)

## Scope

- 3D marker trajectories and real-time-scale animation.
- Pelvis, thigh, shank and foot reference frames; static calibration and relative rotation matrices.
- Intrinsic XYZ Cardan angles for bilateral hip, knee and ankle parameters.
- Angular parameter rates and second derivatives; zero-phase Butterworth filter and residual-based cutoff selection.
- Knee gait-cycle analysis, comparison with healthy-gait literature and model limitations.

## Reproduce the measured analysis

```bash
cd HW01_Gait_Kinematics
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/test_pipeline.py
python src/get_data.py --selected
python src/validate_c3d_pair.py --start 10 \
  --walk data/raw/p1_trial20.c3d --static data/raw/p1_standing_1.c3d
python src/analyze.py --mode real --start 10 --force-events \
  --walk data/raw/p1_trial20.c3d --static data/raw/p1_standing_1.c3d
python src/test_outputs.py --mode real
```

On Windows use `.venv\Scripts\Activate.ps1`. Install FFmpeg for MP4; otherwise the animation writer uses GIF. To skip animation use `--no-animation`.

`--selected` transfers about 3.5 MB from the public archive. Measured output includes 33 plots per figure set, two animation variants, CSV tables, rotation matrices, and LaTeX values under `results/real/`. The gait-event CSV records force-based contact times and their agreement with heel motion.

## Synthetic regression test

```bash
python src/make_demo.py
python src/analyze.py --mode demo
python src/test_outputs.py
```

This test saves the generated fixture in `data/demo/` and outputs labeled `SYNTHETIC DEMO` in `results/demo/`.

## Report

The Persian report uses the homework template, selected quality-control figures, and the measured values from `../results/real/`. Run `xelatex -halt-on-error main.tex` twice from `report/`. The [report build guide](report/README.md) covers fonts, local cover assets, and the synthetic CI build.

## References

- Van der Zee, Mundinger & Kuo (2022), [Scientific Data](https://doi.org/10.1038/s41597-022-01817-1), [raw dataset](https://doi.org/10.6084/m9.figshare.19718500).
- Fukuchi, Fukuchi & Duarte (2018), [PeerJ](https://doi.org/10.7717/peerj.4640).
- Winter (2009), Biomechanics and Motor Control of Human Movement, 4th ed.
- Farzam Farahmand, Musculoskeletal Biomechanics lecture notes.
- ChatGPT assistance in research, coding and report drafting; student verification of the final analysis is required.
