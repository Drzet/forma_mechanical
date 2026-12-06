"""Audit binary STL facet normals. Optionally write a new, normals-only copy.

Requires NumPy. Supply a closed, independently verified single exterior shell.
"""
import argparse
from pathlib import Path
import struct
import numpy as np

RECORD = np.dtype([('normal', '<f4', 3), ('vertices', '<f4', (3, 3)), ('attr', '<u2')])


def inspect(path):
    data = bytearray(Path(path).read_bytes())
    if len(data) < 84:
        raise ValueError('missing binary STL header')
    count, = struct.unpack_from('<I', data, 80)
    if not count or len(data) != 84 + 50 * count:
        raise ValueError('empty mesh or invalid binary STL length')
    records = np.frombuffer(data, dtype=RECORD, offset=84)
    v = records['vertices'].astype(float)
    if not np.isfinite(v).all():
        raise ValueError('nonfinite vertex')
    cross = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    length = np.linalg.norm(cross, axis=1)
    if np.any(length == 0):
        raise ValueError('zero-area triangle')
    unit = cross / length[:, None]
    normal = records['normal'].astype(float)
    # Repair invalid vectors and directions inconsistent with the facet hemisphere.
    bad = ~np.isfinite(normal).all(axis=1) | (np.einsum("ij,ij->i", normal, unit) <= 0)
    return data, records, unit, bad, length / 2


def verify_shell(records):
    """Require one connected oriented triangular sheet and one disk fan per vertex."""
    v, inv = np.unique(records['vertices'].reshape(-1, 3), axis=0, return_inverse=True)
    faces = inv.reshape(-1, 3)
    links = [{} for _ in v]
    for a, b, c in faces.tolist():
        for centre, start, end in ((a,b,c), (b,c,a), (c,a,b)):
            if start in links[centre]:
                raise ValueError('duplicate oriented edge')
            links[centre][start] = end
    for link in links:
        start = next(iter(link))
        current = start
        visited = set()
        while current in link and current not in visited:
            visited.add(current)
            current = link[current]
        if current != start or len(visited) != len(link):
            raise ValueError('boundary edge or nonmanifold vertex fan')
    seen = {0}
    stack = [0]
    while stack:
        for neighbour in links[stack.pop()]:
            if neighbour not in seen:
                seen.add(neighbour)
                stack.append(neighbour)
    if len(seen) != len(v):
        raise ValueError('expected a single connected shell')
    a, b, c = (v.astype(float) - v[0])[faces].transpose(1, 0, 2)
    if np.sum(a * np.cross(b, c)) <= 0:
        raise ValueError('expected positive signed volume')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mesh', type=Path)
    parser.add_argument('--out', type=Path, help='new copy after independent topology and winding checks')
    args = parser.parse_args()
    data, records, unit, bad, area = inspect(args.mesh)
    print(f'faces={len(area)} normal_mismatches={bad.sum()} min_area_mm2={area.min():.9g}')
    if args.out:
        verify_shell(records)
        records['normal'][bad] = unit[bad]
        with args.out.open('xb') as output:
            output.write(data)


if __name__ == '__main__':
    main()
