"""Reproduce the A/B grouping experiment and check final STL topology and normal repair."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'recipes'))
sys.path.insert(0, str(root / 'scripts'))
from flanged_elbow import generate
from stl_normals import inspect, verify_shell
import numpy as np


def run(exe, tag, folder):
    _, paths = generate(tag, str(folder), forma=str(exe), run=False)
    pipe = Path(paths['pipe'])
    grouped = pipe.read_text()
    old = 'ribs = rib_p | add(rib_n)\npart = body | add(ribs)'
    assert grouped.count(old) == 1
    for mode, script in [('grouped', grouped), ('sequential', grouped.replace(
            old, 'part = body | add(rib_p)\npart = part | add(rib_n)'))]:
        p = folder / f'{tag}_{mode}.pipe'
        p.write_text(script)
        output = p.with_suffix('.stl')
        r = subprocess.run([exe, 'eval', '--strict', '--json', '--out', output, p],
                           capture_output=True, text=True)
        report = json.loads(r.stdout or r.stderr)
        if tag == 'A' and mode == 'sequential':
            assert r.returncode and 'non-manifold' in report['error'], report
            print(tag, mode, report['error'])
            continue
        assert r.returncode == 0 and report['ok'], report
        part = report['parts']['part']
        assert part['components'] == 1 and part['genus'] == 10 and part['watertight']
        if mode == 'grouped':
            assert report['parts']['ribs']['components'] == 2
        data, records, _, bad, areas = inspect(output)
        verify_shell(records)
        repaired = output.with_suffix('.fixed.stl')
        subprocess.run([sys.executable, root/'scripts/stl_normals.py', output, '--out', repaired],
                       check=True)
        fixed, _, _, remaining, _ = inspect(repaired)
        assert not remaining.any() and data[:84] == fixed[:84]
        before = np.frombuffer(data, np.uint8, offset=84).reshape(-1, 50)
        after = np.frombuffer(fixed, np.uint8, offset=84).reshape(-1, 50)
        assert np.array_equal(before[:, 12:], after[:, 12:])
        assert np.array_equal(before[~bad], after[~bad])
        print(tag, mode, len(areas), 'faces;', int(bad.sum()), 'normal repairs')


if __name__ == '__main__':
    exe = Path(sys.argv[1]).resolve()
    assert subprocess.check_output([exe, '--version'], text=True).strip() == 'forma 0.4.5'
    with TemporaryDirectory() as tmp:
        for tag in 'AB':
            run(exe, tag, Path(tmp))
