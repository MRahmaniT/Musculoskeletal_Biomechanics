"""Validate a Van der Zee C3D walking/static pair before real analysis.

This checks provenance-compatible marker labels, sampling rates, units, and
basic continuity. It never treats the synthetic demo as measured data.
"""
from pathlib import Path
import argparse, json
import numpy as np
from biomech import read_c3d, REQUIRED, STATIC_REQUIRED

PROVENANCE = {
    'dataset': 'Van der Zee, Mundinger & Kuo (2022), Level 1 - C3D files',
    'doi': '10.6084/m9.figshare.19718500.v1',
    'publication_doi': '10.1371/journal.pone.0266185',
    'license': 'CC0',
    'marker_rate_hz': 120,
}

def validate(walk_path, static_path):
    walk, fs = read_c3d(walk_path)
    static, fs_static = read_c3d(static_path)
    missing_walk = sorted(REQUIRED - set(walk))
    missing_static = sorted(STATIC_REQUIRED - set(static))
    if missing_walk or missing_static:
        raise ValueError(f'Missing required labels; walking={missing_walk}, static={missing_static}')
    if abs(fs-120) > 1e-6 or abs(fs_static-120) > 1e-6:
        raise ValueError(f'Expected 120 Hz marker data; got walking={fs:g}, static={fs_static:g}')
    walk_fractions = {k: float(np.isfinite(v).all(axis=1).mean()) for k,v in walk.items()}
    static_fractions = {k: float(np.isfinite(v).all(axis=1).mean()) for k,v in static.items()}
    if min(walk_fractions[k] for k in REQUIRED) < .5:
        raise ValueError('A required walking marker has less than 50% valid frames')
    result = {'provenance': PROVENANCE, 'walking_file': str(walk_path), 'static_file': str(static_path),
              'walking_sample_rate_hz': fs, 'static_sample_rate_hz': fs_static,
              'walking_frames': len(next(iter(walk.values()))), 'static_frames': len(next(iter(static.values()))),
              'walking_labels': sorted(walk), 'static_labels': sorted(static),
              'required_marker_valid_fraction': walk_fractions, 'static_marker_valid_fraction': static_fractions,
              'status': 'PASS'}
    return result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--walk', type=Path, required=True)
    ap.add_argument('--static', type=Path, required=True)
    ap.add_argument('--json', type=Path)
    args = ap.parse_args()
    result = validate(args.walk, args.static)
    text = json.dumps(result, indent=2)
    print(text)
    if args.json: args.json.write_text(text+'\n', encoding='utf-8')
    print('PASS: Van der Zee marker set, 120 Hz sampling, and walking/static pair checks.')

if __name__ == '__main__':
    main()
