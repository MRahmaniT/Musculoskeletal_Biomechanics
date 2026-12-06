# Data provenance

## Synthetic demonstration

Run `python src/make_demo.py` from the homework directory to create `data/demo/synthetic_walk.csv` and `data/demo/synthetic_static.csv`. These deterministic marker trajectories are generated for numerical testing; they are not human measurements. Coordinates are in metres and timestamps in seconds.

## Experimental dataset

Van der Zee, Mundinger & Kuo (2022), [paper](https://doi.org/10.1038/s41597-022-01817-1), [Level 1 archive](https://doi.org/10.6084/m9.figshare.19718500). Download a walking trial and the matching static calibration trial into `data/raw/`. Follow the assignment README for selection and marker-label checks. The C3D pipeline has not been validated on actual downloaded trials. Do not mix measured and synthetic outputs.
# Dataset provenance and real-data validation

The intended measured-data source is **Van der Zee, Mundinger & Kuo (2022),
Level 1 – C3D files**: [Figshare DOI 10.6084/m9.figshare.19718500](https://doi.org/10.6084/m9.figshare.19718500).
The Figshare API record identifies the archive as raw C3D marker positions and
ground-reaction-force data, sampled at 120 Hz for markers, and licensed CC0.

The published marker labels used by this pipeline are:

```text
LASI RASI SACR; LGTR RGTR; LTH1-3 RTH1-3; LSH1-3 RSH1-3;
LCAL RCAL; L5TH R5TH; LLML RLML; LLEP RLEP; LMEP RMEP; LMML RMML
```

The pipeline keeps the C3D laboratory coordinates intact in
`processed/raw_window_m.csv` and reports the analysis-frame convention in
`tables/metadata.json`: right/lateral X, anterior Y, superior Z after the
static reference transform. A walking file and a static file must come from
the same participant/session. Run the validator before analysis:

```bash
python src/validate_c3d_pair.py \
  --walk data/raw/WALK.c3d \
  --static data/raw/STATIC.c3d \
  --json data/raw/validation.json
```

The five-second window is selected only after required-marker continuity is
checked. The synthetic CSVs under `data/demo/` are test fixtures and are never
reported as experimental measurements.
