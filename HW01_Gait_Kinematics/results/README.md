# Generated results

Run the analysis to generate `demo/` or `real/` separately. Outputs include three-dimensional marker visualizations, local coordinate frames, residual and frequency analysis, eight angle/velocity/acceleration plot sets, knee cycle analysis, animation, CSV tables, rotation matrices and LaTeX variables.

Generated outputs are intentionally excluded from Git; they are reproducible using the source code. Synthetic results are not clinical evidence.
# Output variants

Each analysis run produces two presentation versions under `results/<mode>/`:

- `figures/brief/` and `animations/brief/`: clean, report-ready views with
  readable typography and no crowded marker labels.
- `figures/complete/` and `animations/complete/`: annotated views with all
  marker labels, offsets, and callout boxes for inspection.

The legacy paths such as `figures/01_marker_locations.png` remain the brief
version so the existing LaTeX report continues to compile unchanged.

`demo` outputs are synthetic validation only. Measured outputs are created by
`--mode real` after running `src/validate_c3d_pair.py` on a matched walking /
static C3D pair from the Van der Zee et al. dataset.
