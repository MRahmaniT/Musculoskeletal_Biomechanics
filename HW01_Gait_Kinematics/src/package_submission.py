"""Package the measured-data homework, leaving local-only files out of Git."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from test_outputs import ROOT, check_outputs


REPORT = 'HW01_Gait_Kinematics_Report'
RESULTS = Path('results/real')
FILES = (
    'README.md', 'requirements.txt',
    'data/van_der_zee_provenance.json', 'data/raw/p1_trial20.c3d',
    'data/raw/p1_standing_1.c3d', 'data/raw/validation.json',
    f'report/{REPORT}.tex', 'report/HomeWorkTemplate.sty',
    'report/student.tex', 'report/assets/Sharif_logo.png',
    'src/analyze.py', 'src/biomech.py', 'src/get_data.py',
    'src/validate_c3d_pair.py', 'src/test_pipeline.py', 'src/test_outputs.py',
    RESULTS/'report_values.tex', RESULTS/'processed/raw_window_m.csv',
    RESULTS/'processed/reference_window_m.csv', RESULTS/'processed/rotation_matrices.npz',
    *(RESULTS/'tables'/f'{name}.csv' for name in (
        'acceleration_filter_first', 'acceleration_filter_last', 'acceleration_raw',
        'angles_filtered', 'angles_raw', 'cutoff_residuals', 'gait_events',
        'knee_cycle_metrics', 'knee_cycles', 'marker_inventory', 'summary',
        'velocity_filter_first', 'velocity_filter_last', 'velocity_raw',
    )),
    RESULTS/'tables/metadata.json',
)


def archive_members(root):
    yield Path(f'report/{REPORT}.pdf'), f'{REPORT}.pdf'
    for file in FILES:
        yield Path(file), Path(file).as_posix()
    for variant in ('brief', 'complete'):
        for file in sorted((root/RESULTS/'figures'/variant).rglob('*.png')):
            relative = file.relative_to(root)
            yield relative, relative.as_posix()
        animation = RESULTS/'animations'/variant/f'gait_{variant}_1x.mp4'
        if not (root/animation).is_file():
            animation = animation.with_suffix('.gif')
        yield animation, animation.as_posix()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('student_id', help='Numeric student ID for the ZIP filename')
    parser.add_argument('--output-dir', type=Path, default=Path.cwd())
    args = parser.parse_args()
    if not re.fullmatch(r'[0-9]+', args.student_id):
        parser.error('student_id must contain only digits')
    archive = args.output_dir.resolve()/f'MSB-HW1-{args.student_id}.zip'

    try:
        if archive.exists():
            raise ValueError(f'Archive already exists: {archive}')
        check_outputs('real')
        student = (ROOT/'report/student.tex').read_text(encoding='utf-8')
        if not re.search(rf'\\lr\{{{args.student_id}\}}', student):
            raise ValueError('Student ID does not match report/student.tex')
        spec = json.loads((ROOT/'data/van_der_zee_provenance.json').read_text(encoding='utf-8'))
        for filename, key in (('p1_trial20.c3d', 'walking_sha256'),
                              ('p1_standing_1.c3d', 'static_sha256')):
            digest = hashlib.sha256((ROOT/'data/raw'/filename).read_bytes()).hexdigest()
            if digest != spec['report_selection'][key]:
                raise ValueError(f'Unexpected C3D checksum: {filename}')
        with TemporaryDirectory(dir=archive.parent) as tmp:
            candidate = Path(tmp)/archive.name
            with ZipFile(candidate, 'w', compression=ZIP_DEFLATED) as bundle:
                for source, name in archive_members(ROOT):
                    if not (ROOT/source).is_file() or not (ROOT/source).stat().st_size:
                        raise ValueError(f'Missing or empty submission file: {source}')
                    bundle.write(ROOT/source, arcname=name)
            with ZipFile(candidate) as bundle:
                if bad_file := bundle.testzip():
                    raise ValueError(f'Archive integrity check failed: {bad_file}')
            candidate.rename(archive)
    except (AssertionError, OSError, ValueError) as exc:
        parser.exit(1, f'Submission not created: {exc or "real output validation failed"}\n')
    print(archive)


if __name__ == '__main__':
    main()
