"""Run with python tests/regression.py /path/to/forma (v0.4.5). Stdlib only."""
import json
import math
from pathlib import Path
import subprocess
import sys

exe = sys.argv[1]
root = Path(__file__).resolve().parents[1]
if subprocess.check_output([exe, "--version"], text=True).strip() != "forma 0.4.5":
    raise SystemExit("Expected forma 0.4.5")
passed = []


def evaluate(name, code, *, exit_code=0, contains="", **expected):
    result = subprocess.run([exe, "eval", "--strict", "--json", "-"], input=code,
                            text=True, capture_output=True, timeout=40)
    assert result.returncode == exit_code, (name, result.stdout, result.stderr)
    assert contains in result.stdout + result.stderr, (name, result.stdout)
    if exit_code == 0:
        report = json.loads(result.stdout)
        assert report["ok"]
        p = report["parts"]["a"]
        assert p["watertight"] and p["consistent_winding"]
        for key, want in expected.items():
            got = p[key]
            pairs = zip(got, want, strict=True) if isinstance(want, list) else [(got, want)]
            assert all(math.isclose(x, y, rel_tol=2e-5, abs_tol=1e-6) for x, y in pairs), (name, key, got, want)
    passed.append(name)


def polygon_unit(n):
    return n / 2 * math.sin(2 * math.pi / n)


def recipe(name):
    return (root / "recipes" / (name + ".pipe")).read_text()


evaluate("placed box", "a=box(2,4,6,rot=(90,0,90),at=(10,20,50),z0=3)",
         size=[6,2,4], bbox_min=[7,19,3])
evaluate("extruded keyed profile", "a=extrude2d([(0,0),(7,0),(7,1),(2,1),(2,4),(0,4)],2,5)",
         volume=39, verts=12)
profile = "[(0,0),(7,0),(7,4),(0,4)]"
sections = f"[(0,{profile}),(5,{profile})]"
for n, actual in [(8,8),(22,22),(144,128)]:
    evaluate("loft"+str(n), f"a=loft({sections},{n},align=false)", verts=2*actual,
             contains="clamped" if n>128 else "")
evaluate("corner-lock", f"a=loft({sections},22)", volume=140)
# spacing=22/8=2.75, corner cuts with adjacent legs (1.5,1.25) twice.
evaluate("corner-loss", f"a=loft({sections},8)", volume=(28-2*1.5*1.25/2)*5)
evaluate("sweep frame", "a=sweep([(0,0),(3,0),(3,1),(0,1)],[(0,0,0),(0,0,7)])",
         bbox_min=[-1,0,0], bbox_max=[0,3,7], volume=21)
evaluate("sweep index taper", "a=sweep([(-1,-1),(1,-1),(1,1),(-1,1)],[(0,0,0),(0,0,2),(0,0,8)],scale_end=3)",
         volume=2*(4+8+16)/3+6*(16+24+36)/3)
evaluate("sheet midpoint", "a=sheet([[(0,0,0),(5,0,0)],[(0,3,0),(5,3,0)]],2)",
         bbox_min=[0,0,-1], bbox_max=[5,3,1], volume=30)
evaluate("sleeve", recipe("sleeve"), genus=1, components=1, volume=polygon_unit(96)*((144-16)*4+(81-16)*8))
evaluate("compound counterbores", recipe("counterbores"), genus=2, components=1,
         volume=30*18*6-2*polygon_unit(32)*(1.5**2*4+3**2*2))
evaluate("quarter bend", recipe("bend"), bbox_min=[-2,-2,6], bbox_max=[60,2,68])
evaluate("twist full rotation", 'a=box(2,2,6) | deform("twist",angle=90)',size=[2*math.sqrt(2),2*math.sqrt(2),6])
evaluate("taper ends", 'a=box(4,2,8) | deform("taper",factor=0.5)', size=[6,3,8])
evaluate("curve longitudinal fit", 'a=box(2,4,8) | deform("curve",path=[(0,0,0),(0,0,19)])', size=[2,4,19])
evaluate("lattice affine", 'a=box(2) | deform("lattice",corners=[(0,0,1),(3,0,1),(0,4,1),(3,4,1),(1,0,6),(4,0,6),(1,4,6),(4,4,6)])',
         size=[4,4,5], volume=60)
for op in ["shell(1)", "solidify(1,offset=-1,open_top=true)"]:
    evaluate(op, f"a=box(10,8,6) | {op}", volume=480-8*6*5)
evaluate("keep negative half", "a=box(4) | bisect((0,0,1),1)", size=[4,4,3], volume=48)
evaluate("positive gap", "a=box(2)\nb=box(2,at=(5,0,0))\nd=clearance(a,b)\na=box(d)", size=[3,3,3])
evaluate("negative radius", "a=revolve([(-1,0),(2,2)])",exit_code=1,contains="negative radius")
evaluate("bad sweep", "a=tube([(0,0,0),(1,0,0),(0,0,0)],.1)", exit_code=1)
evaluate("issue 184", "a=extrude2d([(0,0),(20,0),(20,10),(0,10),(-1,5)],0,1,holes=[[(.5,5),(1.5,4),(2.5,5),(1.5,6)]])",
         exit_code=3, contains="invariant")
evaluate("issue 186 metres", "a=cyl(.001,.02)\nsection(a,0)", contains="loops=64")
evaluate("issue 186 mm", 'units("mm")\na=cyl(1,20)\nsection(a,0)', contains="loops=1 ")
evaluate("issue 190", "a=box(1.5,2,2) | move(3.75,1.5,3) | add(box(1,2,1.5),at=(2.5,3.5,1.25)) | add(box(2,1,2),at=(2.5,1,2))",
         exit_code=3, contains="invariant")
evaluate("issue 184 cutter workaround", "a=extrude2d([(0,0),(20,0),(20,10),(0,10),(-1,5)],0,1) | cut(extrude2d([(.5,5),(1.5,4),(2.5,5),(1.5,6)],-.1,1.1))", volume=203, genus=1)
rail="[(0,0,i) for i in range(257)]"
profile="[(0,0),(2,0),(0,2)]"
evaluate("plain sweep long rail", f"a=sweep({profile},{rail})", volume=512)
evaluate("advanced sweep long rail", f"a=sweep({profile},{rail},twist=1)", exit_code=1, contains="256")
print(f"{len(passed)} passed: " + ", ".join(passed))
