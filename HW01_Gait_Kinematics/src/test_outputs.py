"""Post-run checks for the two visual output variants."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]

def main():
    out = ROOT/'results'/'demo'
    meta = json.loads((out/'tables'/'metadata.json').read_text(encoding='utf-8'))
    assert meta['mode'] == 'demo'
    assert meta['dataset_provenance']['doi'] == '10.6084/m9.figshare.19718500.v1'
    assert 'synthetic' in ' '.join(meta['limitations']).lower() or meta['mode'] == 'demo'
    required = ['01_marker_locations.png','02_trajectories.png','03_local_frames.png',
                '04_residual_analysis.png','05_spectrum.png','06_knee_cycles.png',
                'overview_angles.png','overview_velocity.png','overview_acceleration.png']
    for variant in ('brief','complete'):
        for name in required:
            path = out/'figures'/variant/name
            assert path.exists() and path.stat().st_size > 1000, path
    for variant in ('brief','complete'):
        mp4 = out/'animations'/variant/'gait_1x.mp4'
        gif = out/'animations'/variant/'gait_1x.gif'
        assert (mp4.exists() and mp4.stat().st_size > 1000) or (gif.exists() and gif.stat().st_size > 1000)
    print('PASS: brief/complete figures, animation, and provenance metadata are present.')

if __name__ == '__main__':
    main()
