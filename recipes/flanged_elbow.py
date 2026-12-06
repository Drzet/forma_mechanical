#!/usr/bin/env python3
"""Parametric 90-degree rectangular-to-round duct elbow adapter.

One canonical source produces every variant.  For a variant the script

  1. builds a single closed triangle mesh for the *body* (inlet flange, swept
     duct with rounded-rectangle -> circle morph, straight outlet extension and
     outlet flange) as one ring cycle, so no Boolean is needed to join them;
  2. builds two closed rib solids that follow the curved duct;
  3. writes both as OBJ and emits a Forma-Pipe script that unions the ribs and
     cuts the bolt holes / counterbores, then exports a binary STL.

Run:
    python recipes/flanged_elbow.py --variant A --out .
    python recipes/flanged_elbow.py --variant B --out .

All lengths are millimetres.  Datum: inlet flange lies in the XY plane, its
centre on the Z axis, Z = 0 .. flange_t.  The bend centreline is a quarter
circle of radius `bend_radius` in the XZ plane, centre (R, 0, flange_t),
starting at (0, 0, flange_t) with tangent +Z and ending at (R, 0, flange_t+R)
with tangent +X.  The outlet flange is derived from the bend radius: its inner
face sits `outlet_standoff` beyond the arc end and it is `outlet_flange_t`
thick, so its centre is (R + standoff + t/2, 0, flange_t + R).

The lumen (bore) is the morphed base surface: at the inlet it is the rounded
rectangle `inlet_opening`, at the outlet a circle of radius `outlet_bore/2`.
Corresponding points are matched by polar angle about the section centre and
the radial distance is interpolated linearly along the arc.  The duct wall is
the outward normal offset of that section by `wall` inside the section plane,
using sampled section tangents. Verify the exported offset independently.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys



TAU = 2.0 * math.pi
QUARTER = math.pi / 2.0


def find_forma():
    """Locate the Forma executable, preferring a native build (import support).

    Order: $FORMA, the native install under ~/Tools/Forma, then PATH.  The
    npm/WASM ``forma`` shim cannot import OBJ meshes, so the native executable
    is required for the load()-based pipeline.
    """
    env = os.environ.get("FORMA")
    if env and os.path.exists(env):
        return env
    native = os.path.expanduser(os.path.join("~", "Tools", "Forma", "forma.exe"))
    if os.path.exists(native):
        return native
    return "forma.exe" if os.name == "nt" else "forma"

# ---------------------------------------------------------------- parameters
COMMON = dict(
    # inlet flange, XY plane, Z = 0 .. flange_t
    inlet_flange=(84.0, 64.0, 6.0),   # outer width, height, corner radius
    flange_t=6.0,
    inlet_hole=(37.0, 26.0),          # |x|, |y| of the four bolt holes
    hole_d=5.2,                       # through-hole diameter (both flanges)
    cb_d=9.0,                         # counterbore diameter (both flanges)
    cb_depth=3.0,                     # counterbore depth (both flanges)
    # outlet flange, YZ plane; X position derived from bend_radius
    outlet_standoff=6.0,              # arc end -> flange inner face
    outlet_flange_t=8.0,
    outlet_hole_n=5,
    outlet_hole_start=20.0,           # deg, from +Y towards +Z
    # ribs
    rib_width=3.0,
    rib_inset=10.0,                   # arc length inset from each arc endpoint
    rib_embed=1.0,                    # penetration into the duct wall
    # discretisation (see docs/approximation-error budget in the report)
    section_pts=96,                   # polar samples per cross-section
    arc_stations=80,                  # stations along the quarter arc
    rib_stations=64,                  # stations along a rib
    hole_N=32,                        # cylinder facets for bolt holes
    cb_N=48,                          # cylinder facets for counterbores
)

VARIANTS = {
    "A": dict(COMMON,
              bend_radius=60.0,
              inlet_opening=(60.0, 40.0, 4.0),
              outlet_bore=44.0,
              outlet_flange_d=68.0,
              outlet_pcd=56.0,
              wall=3.0,
              rib_protrusion=2.0),
    "B": dict(COMMON,
              bend_radius=75.0,
              inlet_opening=(64.0, 44.0, 4.0),
              outlet_bore=50.0,
              outlet_flange_d=76.0,
              outlet_pcd=64.0,
              wall=4.0,
              rib_protrusion=3.0),
}


def derive(cfg):
    """Expand the named parameters into every dependent coordinate."""
    d = dict(cfg)
    R = cfg["bend_radius"]
    ft = cfg["flange_t"]
    d["arc_centre"] = (R, 0.0, ft)
    d["arc_start"] = (0.0, 0.0, ft)
    d["arc_end"] = (R, 0.0, ft + R)
    d["arc_length"] = R * QUARTER
    d["flange_x0"] = R + cfg["outlet_standoff"]
    d["flange_x1"] = R + cfg["outlet_standoff"] + cfg["outlet_flange_t"]
    d["flange_centre"] = (0.5 * (d["flange_x0"] + d["flange_x1"]), 0.0, ft + R)
    d["bore_r"] = cfg["outlet_bore"] / 2.0
    d["out_flange_r"] = cfg["outlet_flange_d"] / 2.0
    d["pcd_r"] = cfg["outlet_pcd"] / 2.0
    d["outer_r"] = d["bore_r"] + cfg["wall"]
    d["rib_phi0"] = cfg["rib_inset"] / R
    d["rib_phi1"] = QUARTER - cfg["rib_inset"] / R
    return d


# ------------------------------------------------------------- mesh plumbing
class Mesh:
    def __init__(self):
        self.v = []
        self.f = []

    def ring(self, pts):
        base = len(self.v)
        self.v.extend(pts)
        return list(range(base, base + len(pts)))

    def bridge(self, rings):
        """Quads between consecutive equal-length rings, then two triangles."""
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            n = len(r0)
            if len(r1) != n:
                raise ValueError("ring length mismatch")
            for j in range(n):
                k = (j + 1) % n
                a, b = r0[j], r0[k]
                c, d = r1[k], r1[j]
                self.f.append((a, b, c))
                self.f.append((a, c, d))

    def cap(self, ring, sign):
        for j in range(1, len(ring) - 1):
            if sign > 0:
                self.f.append((ring[0], ring[j], ring[j + 1]))
            else:
                self.f.append((ring[0], ring[j + 1], ring[j]))

    def volume(self):
        vol = 0.0
        for a, b, c in self.f:
            p, q, r = self.v[a], self.v[b], self.v[c]
            vol += (p[0] * (q[1] * r[2] - r[1] * q[2])
                    - p[1] * (q[0] * r[2] - r[0] * q[2])
                    + p[2] * (q[0] * r[1] - r[0] * q[1])) / 6.0
        return vol

    def flip(self):
        self.f = [(a, c, b) for a, b, c in self.f]

    def manifold_check(self, name=""):
        """Closed 2-manifold: every edge used exactly twice, opposite winds."""
        edges = {}
        for a, b, c in self.f:
            for p, q in ((a, b), (b, c), (c, a)):
                if p == q:
                    raise ValueError("degenerate face in " + name)
                key = (min(p, q), max(p, q))
                edges.setdefault(key, []).append(p < q)
        for key, uses in edges.items():
            if len(uses) != 2 or uses[0] == uses[1]:
                raise ValueError("non-manifold edge %s in %s" % (key, name))
        return len(self.f)

    def ensure_outward(self, name=""):
        v = self.volume()
        if v < 0:
            self.flip()
            v = -v
        if v <= 1e-9:
            raise ValueError("degenerate solid " + name)
        return v

    def write_obj(self, path):
        with open(path, "w", encoding="ascii", newline="\n") as fh:
            fh.write("# elbow adapter body\n")
            for p in self.v:
                fh.write("v %.9f %.9f %.9f\n" % p)
            for t in self.f:
                fh.write("f %d %d %d\n" % (t[0] + 1, t[1] + 1, t[2] + 1))


# ----------------------------------------------------------- profile helpers
def rr_rho(theta, A, B, r):
    """Polar radius of the rounded rectangle |x|<=A, |y|<=B, corner radius r."""
    if not (0 < r < min(A, B)):
        raise ValueError("corner radius out of range")
    t = theta % TAU
    if t > math.pi:
        t = TAU - t
    if t > QUARTER:
        t = math.pi - t
    xa, ya = A - r, B - r
    a1 = math.atan2(ya, A)          # right edge -> corner arc
    a2 = math.atan2(B, xa)          # corner arc -> top edge
    c, s = math.cos(t), math.sin(t)
    if t <= a1:
        return A / c
    if t >= a2:
        return B / s
    b = xa * c + ya * s
    disc = b * b - (xa * xa + ya * ya - r * r)
    if disc < 0.0:
        raise ValueError("corner ray missed")
    return b + math.sqrt(disc)


def offset_outward(pts, t):
    """Outward normal offset of a CCW closed polyline inside the section."""
    n = len(pts)
    out = []
    for i in range(n):
        ax, ay = pts[(i - 1) % n]
        bx, by = pts[(i + 1) % n]
        tx, ty = bx - ax, by - ay
        L = math.hypot(tx, ty)
        if L < 1e-12:
            raise ValueError("degenerate section edge")
        out.append((pts[i][0] + t * ty / L, pts[i][1] - t * tx / L))
    return out


def place(pts2d, centre, e1, e2):
    return [(centre[0] + a * e1[0] + b * e2[0],
             centre[1] + a * e1[1] + b * e2[1],
             centre[2] + a * e1[2] + b * e2[2]) for a, b in pts2d]

# ------------------------------------------------------- section angle grid
def _corner_steps(r_eff, tol):
    """Equal-arc-length steps per 90 deg corner so r_eff*(1-cos(a/2)) <= tol."""
    x = 2.0 * math.acos(max(-1.0, 1.0 - tol / r_eff))
    return max(2, int(math.ceil(QUARTER / x)))


def _corner_polar_angles(A, B, r, nc):
    """Polar angles of a corner arc sampled at equal arc length (quadrant I)."""
    xa, ya = A - r, B - r
    out = []
    for j in range(nc + 1):
        al = QUARTER * j / nc
        out.append(math.atan2(ya + r * math.sin(al), xa + r * math.cos(al)))
    return out


def build_grid(rects, base_n, min_gap=2.0e-3):
    """Shared polar-angle grid: a uniform base resolves the circular features
    and arc-length refinement of every rounded-rectangle corner zone keeps the
    corner sagitta inside the approximation budget.

    `rects` is a list of (A, B, r, nc) rounded rectangles.
    """
    angs = [TAU * k / base_n for k in range(base_n)]
    for (A, B, r, nc) in rects:
        for t in _corner_polar_angles(A, B, r, nc):
            angs.append(t)
            angs.append(math.pi - t)
            angs.append(math.pi + t)
            angs.append(TAU - t)
    angs.sort()
    out = []
    for a in angs:
        if out and (a - out[-1]) < min_gap:
            continue
        out.append(a)
    if len(out) > 2 and (out[0] + TAU - out[-1]) < min_gap:
        out.pop()
    return out


class Sections:
    """Cross-section rings on a shared polar-angle grid."""

    def __init__(self, cfg, d, grid):
        self.ang = list(grid)
        self.n = len(grid)
        self.cs = [math.cos(a) for a in grid]
        self.sn = [math.sin(a) for a in grid]
        self.rb = d["bore_r"]
        A, B, r = cfg["inlet_opening"]
        A, B = A / 2.0, B / 2.0      # stored full width x height
        self.rr_in = [rr_rho(a, A, B, r) for a in grid]
        FW, FH, FR = cfg["inlet_flange"]
        self.rr_fl = [rr_rho(a, FW / 2.0, FH / 2.0, FR) for a in grid]

    def lumen(self, u):
        rb, out = self.rb, []
        for ri, c, s in zip(self.rr_in, self.cs, self.sn):
            rho = (1.0 - u) * ri + u * rb
            out.append((rho * c, rho * s))
        return out

    def flange(self):
        return [(r * c, r * s) for r, c, s in zip(self.rr_fl, self.cs, self.sn)]

    def circle(self, r):
        return [(r * c, r * s) for c, s in zip(self.cs, self.sn)]


def lumen_rho(theta, u, cfg, rb):
    A, B, r = cfg["inlet_opening"]
    A, B = A / 2.0, B / 2.0          # stored full width x height
    return (1.0 - u) * rr_rho(theta, A, B, r) + u * rb


def _poly_deviation(pts, samples):
    """Largest distance from a sampled true-curve point to the closed polyline."""
    n = len(pts)
    worst = 0.0
    for px, py in samples:
        best = float("inf")
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            dx, dy = x2 - x1, y2 - y1
            L2 = dx * dx + dy * dy
            t = 0.0 if L2 <= 0.0 else ((px - x1) * dx + (py - y1) * dy) / L2
            t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
            dd = math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))
            if dd < best:
                best = dd
        if best > worst:
            worst = best
    return worst


def check_grid(cfg, d, sec, tol, per_u=240):
    """Measure the polygonal approximation error of every curved surface."""
    worst = 0.0
    where = ""
    for u in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
        inner = sec.lumen(u)
        samples = []
        for k in range(per_u):
            th = TAU * k / per_u
            rho = lumen_rho(th, u, cfg, d["bore_r"])
            samples.append((rho * math.cos(th), rho * math.sin(th)))
        dev = _poly_deviation(inner, samples)
        if dev > worst:
            worst, where = dev, f"lumen u={u}"
        outer = offset_outward(inner, cfg["wall"])
        osamp = []
        for (px, py), (qx, qy) in zip(samples, samples[1:] + samples[:1]):
            tx, ty = qx - px, qy - py
            L = math.hypot(tx, ty)
            osamp.append((px + cfg["wall"] * ty / L, py - cfg["wall"] * tx / L))
        dev = _poly_deviation(outer, osamp)
        if dev > worst:
            worst, where = dev, f"outer u={u}"
    fsamp = []
    A, B, r = cfg["inlet_flange"]
    A, B, r = A / 2.0, B / 2.0, r
    for k in range(per_u):
        th = TAU * k / per_u
        rho = rr_rho(th, A, B, r)
        fsamp.append((rho * math.cos(th), rho * math.sin(th)))
    dev = _poly_deviation(sec.flange(), fsamp)
    if dev > worst:
        worst, where = dev, "inlet flange"
    for rr in (d["bore_r"], d["outer_r"], d["out_flange_r"]):
        dev = _poly_deviation(sec.circle(rr),
                              [(rr * math.cos(TAU * k / per_u),
                                rr * math.sin(TAU * k / per_u))
                               for k in range(per_u)])
        if dev > worst:
            worst, where = dev, f"circle r={rr}"
    if worst > tol:
        raise ValueError(f"section grid error {worst:.4f} mm at {where} > {tol}")
    return worst, where

# --------------------------------------------------------------- body mesh
def build_body(cfg, d, sec):
    """One closed ring cycle: inlet flange -> duct outer -> outlet flange ->
    bore -> lumen -> back to the inlet flange bottom face."""
    K = cfg["arc_stations"]
    R = d["bend_radius"]
    ft = cfg["flange_t"]
    t = cfg["wall"]
    rb, rf = d["bore_r"], d["out_flange_r"]
    x0, x1 = d["flange_x0"], d["flange_x1"]
    zc = ft + R
    E_FL = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0))
    E_ST = ((0.0, 0.0, -1.0), (0.0, 1.0, 0.0))

    def arc_frame(u):
        phi = QUARTER * u
        c, s = math.cos(phi), math.sin(phi)
        return ((R - R * c, 0.0, ft + R * s), (c, 0.0, -s), (0.0, 1.0, 0.0))

    m = Mesh()
    rings = []
    for z in (0.0, ft):                                    # inlet flange prism
        rings.append(m.ring(place(sec.flange(), (0.0, 0.0, z), *E_FL)))
    for k in range(K + 1):                                # duct outer, arc
        u = k / K
        ctr, e1, e2 = arc_frame(u)
        rings.append(m.ring(place(offset_outward(sec.lumen(u), t), ctr, e1, e2)))
    rings.append(m.ring(place(sec.circle(d["outer_r"]), (x0, 0.0, zc), *E_ST)))
    for x in (x0, x1):                                    # outlet flange
        rings.append(m.ring(place(sec.circle(rf), (x, 0.0, zc), *E_ST)))
    for x in (x1, x0):                                    # bore, walking back
        rings.append(m.ring(place(sec.circle(rb), (x, 0.0, zc), *E_ST)))
    for k in range(K + 1):                                # lumen, arc
        u = 1.0 - k / K
        ctr, e1, e2 = arc_frame(u)
        rings.append(m.ring(place(sec.lumen(u), ctr, e1, e2)))
    rings.append(m.ring(place(sec.lumen(0.0), (0.0, 0.0, 0.0), *E_FL)))
    m.bridge(rings + [rings[0]])
    return m


def build_ribs(cfg, d):
    """Two closed fin solids following the curved duct on the +/-Y walls."""
    R = d["bend_radius"]
    ft = cfg["flange_t"]
    w = cfg["rib_width"]
    prot = cfg["rib_protrusion"]
    embed = cfg["rib_embed"]
    M = cfg["rib_stations"]
    LH = cfg["inlet_opening"][1]
    rb = d["bore_r"]
    phi0, phi1 = d["rib_phi0"], d["rib_phi1"]
    out = []
    for sign in (1.0, -1.0):
        m = Mesh()
        rings = []
        for k in range(M + 1):
            u = k / M
            phi = phi0 + (phi1 - phi0) * u
            ua = phi / QUARTER                  # arc parameter of the station
            c, s = math.cos(phi), math.sin(phi)
            ctr = (R - R * c, 0.0, ft + R * s)
            e1, e2 = (c, 0.0, -s), (0.0, 1.0, 0.0)
            yw = (1.0 - ua) * (LH / 2.0) + ua * rb
            lo, hi = sorted((sign * (yw + embed), sign * (yw - prot)))
            pts = [(-w / 2.0, lo), (w / 2.0, lo), (w / 2.0, hi), (-w / 2.0, hi)]
            rings.append(m.ring(place(pts, ctr, e1, e2)))
        m.bridge(rings)
        m.cap(rings[0], -1.0)
        m.cap(rings[-1], +1.0)
        out.append(m)
    return out


# ------------------------------------------------------------- pipe export
def write_pipe(cfg, d, paths):
    ft = cfg["flange_t"]
    hx, hy = cfg["inlet_hole"]
    hd = cfg["hole_d"] / 2.0
    cr = cfg["cb_d"] / 2.0
    cbp = cfg["cb_depth"]
    ov = 1.0                                     # cutter overrun past free ends
    x0, x1 = d["flange_x0"], d["flange_x1"]
    cx = d["flange_centre"][0]
    zc = d["flange_centre"][2]
    pcd = d["pcd_r"]
    L = ['units("mm")',
         f'body = load("{paths["body"]}")',
         f'rib_p = load("{paths["rib_p"]}")',
         f'rib_n = load("{paths["rib_n"]}")',
         # Merge the two disjoint ribs first, then take a single union with the
         # body.  Chained adds (body|add(rib_p)|add(rib_n)) hit a kernel welding
         # fragility on the second intersection; one combined boolean is robust.
         "ribs = rib_p | add(rib_n)",
         "part = body | add(ribs)"]
    quad = ", ".join("(%g,%g,%g)" % (sx * hx, sy * hy, ft / 2.0)
                     for sx in (1, -1) for sy in (1, -1))
    L.append("part = part | cut(cyl(%g,%g,segs=%d),at=[%s])"
             % (hd, ft + 2 * ov, cfg["hole_N"], quad))
    quad = ", ".join("(%g,%g,%g)" % (sx * hx, sy * hy, (cbp - ov) / 2.0)
                     for sx in (1, -1) for sy in (1, -1))
    L.append("part = part | cut(cyl(%g,%g,segs=%d),at=[%s])"
             % (cr, cbp + ov, cfg["cb_N"], quad))
    pts = []
    for i in range(cfg["outlet_hole_n"]):
        th = math.radians(cfg["outlet_hole_start"] + 360.0 * i / cfg["outlet_hole_n"])
        pts.append((cx, pcd * math.cos(th), zc + pcd * math.sin(th)))
    pos = ", ".join("(%g,%g,%g)" % (cx, y, z) for (_, y, z) in pts)
    L.append("part = part | cut(cyl(%g,%g,segs=%d,axis=x),at=[%s])"
             % (hd, (x1 - x0) + 2 * ov, cfg["hole_N"], pos))
    pos = ", ".join("(%g,%g,%g)" % (x1 + (ov - cbp) / 2.0, y, z) for (_, y, z) in pts)
    L.append("part = part | cut(cyl(%g,%g,segs=%d,axis=x),at=[%s])"
             % (cr, cbp + ov, cfg["cb_N"], pos))
    text = "\n".join(L) + "\n"
    with open(paths["pipe"], "w", encoding="ascii", newline="\n") as fh:
        fh.write(text)
    return text


# ------------------------------------------------------------------- driver
def generate(variant, outdir, tol=0.02, forma=None, run=True):
    cfg = VARIANTS[variant]
    forma = forma or find_forma()
    d = derive(cfg)
    FW, FH, FR = cfg["inlet_flange"]
    LW, LH, LR = cfg["inlet_opening"]
    t = cfg["wall"]
    rects = [(FW / 2.0, FH / 2.0, FR, _corner_steps(FR, tol)),
             (LW / 2.0, LH / 2.0, LR, _corner_steps(LR, tol)),
             (LW / 2.0 + t, LH / 2.0 + t, LR + t, _corner_steps(LR + t, tol))]
    grid = build_grid(rects, cfg["section_pts"])
    sec = Sections(cfg, d, grid)
    err, where = check_grid(cfg, d, sec, tol)

    body = build_body(cfg, d, sec)
    body.ensure_outward("body")
    body.manifold_check()
    ribs = build_ribs(cfg, d)
    for m in ribs:
        m.ensure_outward("rib")
        m.manifold_check()

    paths = {k: os.path.join(outdir, "elbow_%s_%s.obj" % (variant, k))
             for k in ("body", "rib_p", "rib_n")}
    paths["pipe"] = os.path.join(outdir, "elbow_%s.pipe" % variant)
    paths["stl"] = os.path.join(outdir, "elbow_%s.stl" % variant)
    body.write_obj(paths["body"])
    ribs[0].write_obj(paths["rib_p"])
    ribs[1].write_obj(paths["rib_n"])
    write_pipe(cfg, d, paths)

    info = dict(variant=variant, section_pts=len(grid), arc_stations=cfg["arc_stations"],
                body_faces=len(body.f), rib_faces=sum(len(m.f) for m in ribs),
                body_volume=body.volume(), rib_volume=sum(m.volume() for m in ribs),
                grid_error=err, grid_error_at=where, derived=d, cfg=cfg)
    if run:
        cmd = [forma, "eval", "--strict", "--json", "--out", paths["stl"], paths["pipe"]]
        r = subprocess.run(cmd, capture_output=True, text=True)
        info["forma_stdout"] = r.stdout
        info["forma_stderr"] = r.stderr
        info["forma_rc"] = r.returncode
    return info, paths


def main():
    ap = argparse.ArgumentParser(description="Parametric elbow adapter generator")
    ap.add_argument("--variant", required=True, choices=sorted(VARIANTS))
    ap.add_argument("--out", default=".")
    ap.add_argument("--forma", default=None,
                    help="Forma executable (default: auto-detect native build)")
    ap.add_argument("--tol", type=float, default=0.02,
                    help="section approximation budget in mm (default 0.02)")
    ap.add_argument("--no-run", action="store_true", help="write sources only")
    a = ap.parse_args()
    outdir = os.path.abspath(a.out)
    os.makedirs(outdir, exist_ok=True)
    info, paths = generate(a.variant, outdir, tol=a.tol, forma=a.forma,
                           run=not a.no_run)
    print("variant %s: section pts=%d arc stations=%d" %
          (info["variant"], info["section_pts"], info["arc_stations"]))
    print("  body faces=%d volume=%.3f mm^3" % (info["body_faces"], info["body_volume"]))
    print("  rib faces=%d volume=%.3f mm^3" % (info["rib_faces"], info["rib_volume"]))
    print("  section approximation error %.4f mm at %s (budget %.3f)" %
          (info["grid_error"], info["grid_error_at"], a.tol))
    d = info["derived"]
    print("  derived: arc end %s, outlet flange centre %s, X %.1f..%.1f" %
          (d["arc_end"], d["flange_centre"], d["flange_x0"], d["flange_x1"]))
    for k in ("body", "rib_p", "rib_n", "pipe"):
        print("  wrote %s" % paths[k])
    if not a.no_run:
        if info["forma_rc"] != 0:
            print(info["forma_stdout"], info["forma_stderr"], file=sys.stderr)
            return 1
        report = json.loads(info["forma_stdout"])
        part = report["parts"]["part"]
        print(f'  wrote {paths["stl"]} ({part["components"]} component(s), genus {part["genus"]})')
        if report.get("warnings"):
            print(report["warnings"], file=sys.stderr)
        if part["components"] != 1 or part["genus"] != 10:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
