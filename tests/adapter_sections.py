"""Independent geometry checks. Requires numpy, scipy, trimesh, shapely and networkx."""
import sys, json, math
from pathlib import Path
import numpy as np
import trimesh
from shapely.geometry import LineString
from scipy.optimize import linear_sum_assignment

# Independent specification (not imported from generation source).
SPECS = {'A': (50,12,-8,32,26,20,12), 'B': (64,-9,15,35,28,22,14)}
ANGLES = np.arange(2049)*2*np.pi/2048
UNIT = np.column_stack([np.cos(ANGLES),np.sin(ANGLES)])

def expected(z,spec):
    h,x,y,rf,pcd,ro,ri=spec
    if z<8:
        out=[(0,0,42),(0,0,17)]
        out += [(33*math.cos(math.radians(15+60*i)),33*math.sin(math.radians(15+60*i)),4.5 if z<3 else 2.6) for i in range(6)]
    elif z>h-8:
        out=[(x,y,rf),(x,y,ri)]
        out += [(x+pcd*math.cos(math.radians(45+90*i)),y+pcd*math.sin(math.radians(45+90*i)),4.5 if z>h-3 else 2.6) for i in range(4)]
    else:
        t=(z-8)/(h-16)
        out=[(t*x,t*y,25+t*(ro-25)),(t*x,t*y,17+t*(ri-17))]
    return out

def check(path,variant):
    spec=SPECS[variant]; h,x,y,rf,pcd,ro,ri=spec
    mesh=trimesh.load_mesh(path,process=True)
    raw=trimesh.load_mesh(path,process=False)
    exact=math.pi*(8*(42**2-17**2+rf**2-ri**2)+(h-16)/3*(25**2+25*ro+ro**2-17**2-17*ri-ri**2)-10*(5*2.6**2+3*4.5**2))
    zcrit=[0,3,8,h-8,h-3,h]
    levels=sorted(set([float(z) for z in np.arange(.25,h,.5)]+[z+d for z in zcrit for d in [-.01,.01] if 0<z+d<h]))
    max_err=0.; max_dim=0.; max_center=0.; bad=[]
    for z in levels:
        sec=mesh.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
        loops=[] if sec is None else [np.asarray(a)[:,:2] for a in sec.discrete]
        circles=expected(z,spec)
        if len(loops)!=len(circles):
            bad.append(f'z={z}: {len(loops)} loops != {len(circles)}'); continue
        expected_lines=[LineString(UNIT*r+[cx,cy]) for cx,cy,r in circles]
        lines=[LineString(l) for l in loops]
        d=np.array([[a.hausdorff_distance(b) for b in expected_lines] for a in lines]); ii,jj=linear_sum_assignment(d)
        max_err=max(max_err,float(d[ii,jj].max()))
        for i,j in zip(ii,jj):
            pts=loops[i]; cx,cy,r=circles[j]
            # Bounding-box centre and diameter in X/Y; regular polygon bounds within tolerance.
            lo=pts.min(axis=0); hi=pts.max(axis=0)
            max_dim=max(max_dim,float(np.max(abs(hi-lo-2*r))))
            max_center=max(max_center,float(np.linalg.norm((lo+hi)/2-[cx,cy])))
    # Ensure the axial extents and geometric shoulder planes occur where specified.
    shoulder_errors=[float(np.min(abs(mesh.vertices[:,2]-z))) for z in zcrit]
    res=dict(file=str(path),variant=variant,triangles=len(raw.faces),watertight=bool(mesh.is_watertight),winding_consistent=bool(mesh.is_winding_consistent),components=len(mesh.split(only_watertight=False)),euler=int(mesh.euler_number),volume_mm3=float(mesh.volume),analytic_volume_mm3=exact,volume_error_pct=float(100*(mesh.volume/exact-1)),min_triangle_area_mm2=float(raw.area_faces.min()),zero_area_faces=int((raw.area_faces<=1e-12).sum()),duplicate_faces=int(len(mesh.faces)-len(np.unique(np.sort(mesh.faces,axis=1),axis=0))),height_mm=float(mesh.extents[2]),z_min_mm=float(mesh.bounds[0,2]),section_planes=len(levels),section_loop_errors=bad,max_section_hausdorff_mm=max_err,max_section_diameter_error_mm=max_dim,max_section_center_error_mm=max_center,max_shoulder_vertex_z_error_mm=max(shoulder_errors))
    res['pass']=bool(res['watertight'] and res['winding_consistent'] and res['components']==1 and res['euler']==-20 and abs(res['volume_error_pct'])<=.3 and res['zero_area_faces']==0 and res['duplicate_faces']==0 and abs(res['height_mm']-h)<=.1 and abs(res['z_min_mm'])<=.1 and not bad and max_err<=.05 and max_dim<=.1 and max_center<=.1 and max(shoulder_errors)<=.1)
    return res
if __name__=='__main__':
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
    results=[check(root/f'adapter_{v}.stl',v) for v in SPECS]
    print(json.dumps(results,indent=2)); sys.exit(0 if all(r['pass'] for r in results) else 1)
