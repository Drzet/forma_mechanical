"""Replay initial Pipe scripts from the 100 tagged upstream benchmark fixtures.

Usage: python tests/upstream_cases.py /path/to/forma /path/to/forma-source
Only the model case builders are used. The upstream benchmark's separate models,
tokenizer, cross-runtime comparisons and private machine paths are unnecessary.
"""
import ast
from dataclasses import dataclass
import json
import math
import numpy as np
from pathlib import Path
import subprocess
import sys
from typing import Any, Dict, List, Optional, Tuple

exe, source = sys.argv[1:3]
revision = subprocess.check_output(["git","-C",source,"rev-parse","HEAD"],text=True).strip()
assert revision == "afa9ca56b33616542f741b6ebda256ad27cc92d1"
assert subprocess.check_output([exe,"--version"],text=True).strip() == "forma 0.4.5"
bench = Path(source)/"bench"
for filename, names in [("stress_matrix_scenes.py",{"TestCase","build_cases"}),
                        ("stress_matrix_100.py",{"build_extra_80"})]:
    tree = ast.parse((bench/filename).read_text())
    tree.body = [node for node in tree.body if getattr(node,"name",None) in names]
    exec(compile(tree,str(bench/filename),"exec"),globals())
cases = build_cases() + build_extra_80()
assert len(cases) == 100
failed = []
for case in cases:
    call = subprocess.run([exe,"eval","--strict","--json","-"],input=case.code,
                          capture_output=True,text=True,timeout=120)
    if call.returncode or not json.loads(call.stdout)["ok"]:
        failed.append(case.id)
        print(case.id,(call.stderr or call.stdout)[:500])
print(f"{len(cases)-len(failed)}/{len(cases)} initial scenes passed")
sys.exit(bool(failed))
