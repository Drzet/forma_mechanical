"""Sample actual A/B elbow STL facets against the prescribed local section (NumPy)."""
import argparse
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from stl_normals import inspect

# R, inlet half-width and half-height, inlet corner radius, outlet bore radius, wall
SPEC = {'A': (60, 30, 20, 4, 22, 3), 'B': (75, 32, 22, 4, 25, 4)}


def lumen(theta, t, spec):
    _, a, b, rc, bore, _ = spec
    c, s = np.cos(theta), np.sin(theta)
    x, y = abs(c), abs(s)
    hx, hy = a / np.maximum(x, 1e-15), b / np.maximum(y, 1e-15)
    cx, cy = a - rc, b - rc
    dot = cx*x + cy*y
    corner = dot + np.sqrt(np.maximum(dot**2 - cx**2 - cy**2 + rc**2, 0))
    rho = np.where(hx*y <= cy, hx, np.where(hy*x <= cx, hy, corner))
    return ((1-t)*rho + t*bore)[:, None] * np.column_stack((c, s))


def contour(theta, t, spec, wall):
    p = lumen(theta, t, spec)
    if wall:
        tangent = lumen(theta + 1e-6, t, spec) - lumen(theta - 1e-6, t, spec)
        normal = np.column_stack((tangent[:, 1], -tangent[:, 0]))
        p += wall * normal / np.linalg.norm(normal, axis=1)[:, None]
    return p


def section_distance(q, t, spec, wall):
    theta = np.arctan2(q[:, 1], q[:, 0])
    for _ in range(8):
        p = contour(theta, t, spec, wall)
        dp = (contour(theta + 1e-5, t, spec, wall) - p) / 1e-5
        step = np.sum((q-p)*dp, axis=1) / np.sum(dp*dp, axis=1)
        theta += np.clip(step, -.12, .12)
    return np.linalg.norm(q - contour(theta, t, spec, wall), axis=1)


def measure(mesh, tag, order=4):
    if order < 3:
        raise ValueError('choose order >=3 for triangle interiors')
    spec = SPEC[tag]
    radius, _, half_height, _, _, wall = spec
    records = inspect(mesh)[1]
    results = [dict(samples=0, over=0, maximum_mm=0., witness=None) for _ in range(2)]
    for start in range(0, len(records), 2500):
        a, b, c = records['vertices'][start:start+2500].astype(float).transpose(1, 0, 2)
        pts = np.concatenate([(i*a + j*b + (order-i-j)*c)/order
                              for i in range(order+1) for j in range(order+1-i)])
        phi = np.arctan2(pts[:, 2]-6, radius-pts[:, 0])
        keep = (phi > 1e-5) & (phi < np.pi/2 - 1e-5)
        pts, phi = pts[keep], phi[keep]
        if not len(pts):
            continue
        q = np.column_stack((radius - np.hypot(pts[:, 2]-6, radius-pts[:, 0]), pts[:, 1]))
        t = phi / (np.pi/2)
        inner = section_distance(q, t, spec, 0)
        outer = section_distance(q, t, spec, wall)
        if not (np.isfinite(inner).all() and np.isfinite(outer).all()):
            raise ValueError('nonfinite contour distance')
        rib = ((abs(q[:, 0]) < 1.65) & (abs(q[:, 1]) > half_height-5)
               & (phi > 10/radius-.005) & (phi < np.pi/2-10/radius+.005))
        for result, dist, mask in zip(results, (inner, outer), ((inner <= outer) & ~rib, outer < inner)):
            ids = np.flatnonzero(mask)
            if len(ids):
                idx = ids[np.argmax(dist[ids])]
                result['samples'] += len(ids)
                result['over'] += int(np.sum(dist[ids] > .05))
                if result['witness'] is None or dist[idx] > result['maximum_mm']:
                    result.update(maximum_mm=float(dist[idx]), witness=pts[idx].tolist())
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mesh')
    parser.add_argument('tag', choices=SPEC)
    parser.add_argument('--order', type=int, default=4)
    args = parser.parse_args()
    results = measure(args.mesh, args.tag, args.order)
    print(json.dumps(dict(zip(('inner', 'outer'), results))))
    sys.exit(int(any(not r['samples'] or r['over'] for r in results)))
