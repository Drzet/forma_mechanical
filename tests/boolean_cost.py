"""Reproducible wall time for a strict perforated plate evaluation, including JSON diagnostics."""
import json
import math
import statistics
import subprocess
import sys
import time
for side in (2,4,8,12):
    points = [(3*x,3*y,0) for x in range(side) for y in range(side)]
    width = 3*side
    center = 1.5*(side-1)
    code = f'a=box({width},{width},2,at=({center},{center},0)) | cut(cyl(0.6,3,16),at={points})'
    times = []
    for _ in range(3):
        start = time.perf_counter()
        report = json.loads(subprocess.check_output([sys.argv[1],"eval","--strict","--json","-"],input=code,text=True))
        times.append(time.perf_counter()-start)
        p = report["parts"]["a"]
        want = 2*(width**2 - side**2 * 8 * .6**2 * math.sin(math.pi/8))
        assert p["genus"] == side**2 and abs(p["volume"]/want-1) < .0001
    print(f'{side**2} holes: {statistics.median(times):.4f} s, {p["tris"]} triangles',flush=True)
