"""Generate a keyed, variable rounded-rectangle duct as OBJ, then export with Forma."""
import argparse
import math
import subprocess
import tempfile
from pathlib import Path


def section(width, height, radius, subdivisions):
    """CCW, same corner and tangent-point indices at every station."""
    for sx, sy, start in [(1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)]:
        for j in range(subdivisions + 1):
            a = math.radians(start + 90 * j / subdivisions)
            yield (sx * (width / 2 - radius) + radius * math.cos(a),
                   sy * (height / 2 - radius) + radius * math.sin(a))


def build(forma, output, bend_radius=60, angle=90, wall=2, stations=48, corner_steps=8,
          inlet=(20, 14, 3), outlet=(28, 18, 5)):
    if not (0 < angle <= 180 and wall > 0 and stations >= 2 and corner_steps >= 1):
        raise ValueError("Require a positive wall, 0 < angle <= 180 and valid sample counts")
    for width, height, r in (inlet, outlet):
        if not (0 < 2*r < min(width, height) and width / 2 + wall < bend_radius):
            raise ValueError("Corner or section reaches its geometric limit")
    vertices, faces = [], []
    n = 4 * (corner_steps + 1)

    def quad(a, b, c, d):
        faces.extend([(a, b, c), (a, c, d)])

    for k in range(stations + 1):
        u = k / stations
        phi = math.radians(angle) * u
        w, h, r = (a + (b-a)*u for a, b in zip(inlet, outlet))
        for offset in (wall, 0):
            for x, y in section(w+2*offset, h+2*offset, r+offset, corner_steps):
                vertices.append((bend_radius-(bend_radius-x)*math.cos(phi), y,
                                 (bend_radius-x)*math.sin(phi)))
        base = k * 2*n + 1
        for j in range(n):
            a, b = base+j, base+(j+1)%n
            if k < stations:
                quad(a, b, b+2*n, a+2*n)
                quad(a+n, a+3*n, b+3*n, b+n)
            if k == 0:
                quad(a, a+n, b+n, b)
            if k == stations:
                quad(a, b, b+n, a+n)
    output = Path(output).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        obj = Path(tmp, "duct.obj")
        with obj.open("w", encoding="ascii") as f:
            for p in vertices:
                f.write("v %.12g %.12g %.12g\n" % p)
            for face in faces:
                f.write("f %d %d %d\n" % face)
        return subprocess.run([forma, "eval", "--strict", "--json", "--out", str(output), "-"],
                              cwd=tmp, input='units("mm")\na=load("duct.obj")\n',
                              text=True, capture_output=True, check=True).stdout


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("forma", help="absolute executable path or command on PATH")
    parser.add_argument("output")
    parser.add_argument("--stations", type=int, default=48)
    parser.add_argument("--corner-steps", type=int, default=8)
    args = parser.parse_args()
    print(build(args.forma, args.output, stations=args.stations, corner_steps=args.corner_steps))
