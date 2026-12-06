"""Independent STL section checks for the default curved_duct.py fixture.

Requires numpy, scipy, shapely, trimesh and networkx. Supply the exported STL path.
"""
import math
import sys
import numpy as np
import trimesh
from shapely.geometry import LineString, box

mesh = trimesh.load_mesh(sys.argv[1], process=True)
assert mesh.is_watertight and mesh.is_winding_consistent and mesh.euler_number == 0
assert len(mesh.split()) == 1 and mesh.volume > 0
worst = 0
wall_error = 0
# Mid-span cuts miss all model stations. Include planes close to both lips.
for u in [0.0001, 0.9999] + [(k+0.5)/48 for k in range(48)]:
    phi = u * math.pi/2
    c, s = math.cos(phi), math.sin(phi)
    origin = np.array([60*(1-c), 0, 60*s])
    tangent = [s, 0, c]
    radial = np.array([c, 0, -s])
    cut = mesh.section(plane_origin=origin, plane_normal=tangent)
    loops = []
    for ring in cut.discrete:
        p = ring - origin
        loops.append(LineString(np.column_stack((p @ radial, p[:, 1]))))
    assert len(loops) == 2
    inner, outer = sorted(loops, key=lambda line: line.length)
    wall_error = max(wall_error, abs(inner.distance(outer)-2))
    for offset, ring in [(0, inner), (2, outer)]:
        # Independent reference -- outline of the Minkowski sum of a rectangle and disk.
        r = 3 + 2*u
        half_x, half_y = 10+4*u-r, 7+2*u-r
        nominal = box(-half_x,-half_y,half_x,half_y).buffer(r+offset,quad_segs=128).exterior
        worst = max(worst, nominal.hausdorff_distance(ring))
assert worst < 0.05 and wall_error < 0.05, (worst, wall_error)
print(f"50 sections: max discrete Hausdorff {worst:.6f} mm, max minimum-wall error {wall_error:.6f} mm")
