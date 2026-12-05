# Data provenance

## Synthetic demonstration

Run `python src/make_demo.py` from the homework directory to create `data/demo/synthetic_walk.csv` and `data/demo/synthetic_static.csv`. These deterministic marker trajectories are generated for numerical testing; they are not human measurements. Coordinates are in metres and timestamps in seconds.

## Experimental dataset

Van der Zee, Mundinger & Kuo (2022), [paper](https://doi.org/10.1038/s41597-022-01817-1), [Level 1 archive](https://doi.org/10.6084/m9.figshare.19718500). Download a walking trial and the matching static calibration trial into `data/raw/`. Follow the assignment README for selection and marker-label checks. The C3D pipeline has not been validated on actual downloaded trials. Do not mix measured and synthetic outputs.
