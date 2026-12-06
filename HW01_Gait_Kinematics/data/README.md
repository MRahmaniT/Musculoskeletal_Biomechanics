# Data provenance

The report uses participant P1's `p1_trial20.c3d` and `p1_standing_1.c3d` from the CC0 [Level 1 archive](https://doi.org/10.6084/m9.figshare.19718500.v1) published by [Van der Zee, Mundinger & Kuo (2022)](https://doi.org/10.1038/s41597-022-01817-1). Trial 20 uses a 1.25 m/s treadmill speed with preferred step length and frequency. The analyzed window spans 10–15 s from the start of the recorded trial. The [provenance manifest](van_der_zee_provenance.json) records the exact archive members and the files' SHA-256 digests.

Run `python src/get_data.py --selected` from the homework directory. The script retrieves only the ZIP index and selected members using HTTP ranges, verifies the archive CRCs and member hashes, and places the two C3D files in `data/raw/`. If HTTP range requests are unavailable, pass `--selected --archive /path/to/level1.zip` with a local copy of the archive.

The walking and static files were validated at 120 Hz. The walking file has 35 labels, 21 of which define the tracking frames. All required tracking markers are present in every sample in the report window. Force data are sampled at 1,200 Hz. `processed/raw_window_m.csv` preserves the laboratory coordinate axes and converts positions to metres. `processed/reference_window_m.csv` uses the anatomical axes of the static pelvis.

The synthetic CSVs under `data/demo/` are generated regression fixtures. Their charts carry the explicit label `SYNTHETIC DEMO`.
