"""Independent export checks and import round trips. Use an absolute Forma executable path."""
import json
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree

exe=sys.argv[1]
with tempfile.TemporaryDirectory() as temp:
    def run(code,*args):
        result = subprocess.run([exe,"eval","--strict","--json",*args,"-"],cwd=temp,
                                input='units("mm")\n'+code,text=True,capture_output=True,check=True)
        return json.loads(result.stdout)["parts"]["a"]
    for ext in ("stl","obj","glb","3mf","step"):
        filename="part."+ext
        run("a=box(3,4,9,z0=2)", "--out", filename)
        path=Path(temp,filename)
        if ext in ("stl","obj","glb"):
            p=run('a=load("'+filename+'")')
            for key,want in [("bbox_min",[-1.5,-2,2]),("bbox_max",[1.5,2,11])]:
                assert max(abs(a-b) for a,b in zip(p[key],want)) < 1e-5
            assert abs(p["volume"]-108)<1e-4
        if ext=="stl":
            data=path.read_bytes()
            assert len(data)==84+50*struct.unpack_from("<I",data,80)[0]
        elif ext=="3mf":
            with zipfile.ZipFile(path) as archive:
                model=next(n for n in archive.namelist() if n.lower().endswith(".model"))
                assert ElementTree.fromstring(archive.read(model)).attrib["unit"]=="millimeter"
        elif ext=="step":
            step=path.read_text()
            assert "MANIFOLD_SOLID_BREP(" in step and step.count("=PLANE(")==6
print("STL/OBJ/GLB round trips, STL record size, 3MF units and faceted STEP verified")
