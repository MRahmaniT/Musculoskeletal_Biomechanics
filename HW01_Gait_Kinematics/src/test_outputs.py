"""Post-run checks for the two visual output variants."""
from pathlib import Path
import argparse
import csv
import json
import math

ROOT = Path(__file__).resolve().parents[1]

def check_outputs(mode, root=ROOT):
    out = root/'results'/mode
    meta = json.loads((out/'tables'/'metadata.json').read_text(encoding='utf-8'))
    assert meta['mode'] == mode
    assert meta['samples'] == 601 and meta['window_duration_s'] == 5
    assert meta['rotation_orthogonality_error'] < 1e-8
    assert meta['rotation_determinant_error'] < 1e-8
    values = (out/'report_values.tex').read_text(encoding='utf-8')
    if mode == 'real':
        provenance = json.loads((root/'data/van_der_zee_provenance.json').read_text(encoding='utf-8'))
        selection = provenance['report_selection']
        assert meta['dataset_provenance']['doi'] == provenance['dataset_doi']
        assert meta['walk_sha256'] == selection['walking_sha256']
        assert meta['static_sha256'] == selection['static_sha256']
        assert meta['window_start_s'] == selection['window_start_s']
        assert meta['raw_marker_labels'] == 35 and meta['tracking_marker_labels'] == 21
        assert meta['interpolated_marker_frames_window'] == 0
        assert 'MEASURED C3D' in values and 'SYNTHETIC DEMO' not in values
        with (out/'tables/gait_events.csv').open(newline='', encoding='utf-8') as file:
            events = list(csv.DictReader(file))
        assert len(events) == meta['matched_force_onsets'] == 9
        assert all(abs(float(event['difference_ms'])) <= 120 for event in events)
        with (out/'tables/knee_cycle_metrics.csv').open(newline='', encoding='utf-8') as file:
            cycles = {row['side']: int(row['cycles']) for row in csv.DictReader(file)}
        assert cycles == {'R': 4, 'L': 3}
    else:
        assert meta['dataset_provenance']['generator'] == 'src/make_demo.py'
        assert 'SYNTHETIC DEMO' in values
    for table in ('angles_filtered', 'velocity_filter_first', 'acceleration_filter_first'):
        with (out/'tables'/f'{table}.csv').open(newline='', encoding='utf-8') as file:
            samples = list(csv.reader(file))[1:]
        assert len(samples) == meta['samples']
        assert all(len(row) == 9 and all(math.isfinite(float(value)) for value in row) for row in samples)
    required = ['01_marker_locations.png','02_trajectories.png','03_local_frames.png',
                '04_residual_analysis.png','05_spectrum.png','06_knee_cycles.png',
                'overview_angles.png','overview_velocity.png','overview_acceleration.png']
    figures = out/'figures'
    assert all(path.relative_to(figures).parts[0] in ('brief', 'complete')
               for path in figures.rglob('*.png')), 'Unexpected legacy plot outside the two variants'
    for variant in ('brief','complete'):
        assert len(list((out/'figures'/variant).rglob('*.png'))) == 33
        for name in required:
            path = out/'figures'/variant/name
            assert path.exists() and path.stat().st_size > 1000, path
    for variant in ('brief','complete'):
        directory = out/'animations'/variant
        candidates = [directory/f'{stem}.{ext}'
                      for stem in (f'gait_{variant}_1x', 'gait_1x')
                      for ext in ('mp4', 'gif')]
        assert any(p.is_file() and p.stat().st_size > 1000 for p in candidates), directory


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=['demo', 'real'], default='demo')
    args = parser.parse_args()
    check_outputs(args.mode)
    print('PASS: brief/complete figures, animation, and provenance metadata are present.')

if __name__ == '__main__':
    main()
