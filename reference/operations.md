# Forma-Pipe operation catalogue (S)

Use these signatures with the primitive placement rules below. N is a finite whole count; a pair/triple is a numeric list or tuple. Terms such as axis and selector take strings (quote them when ambiguous). Named arguments are case-sensitive. The parser allowlist and exact aliases are in [keywords](keywords.md). Read only the row you need.

| Constructor | Working contract and geometric output |
|---|---|
| box(x,y=x,z=y) | Positive dimensions >1e-9. Eight vertices, six quads, centred at origin. |
| cyl(r,h,N=32,axis=z), prism | Radius to vertices; Z centred. N=3–128. Starts at +X. For a hex nut with across-flats F use r=F/(2 cos(π/6)). |
| cone(rb,rt,h,N=32,axis=...) | h>1e-9, nonnegative radii, at least one >1e-9. Upper/lower Z endpoints ±h/2. N=3–128. End radius ≤1e-9 becomes apex. |
| sphere(r,N=32) | Longitude count clamps 4–96; latitude count clamp(max(12,floor(N/2)),3,48). Odd counts can miss axial extrema. |
| torus(R,r,N=32) | Ring round Z; R and r positive. Major 6–96, minor clamp(max(12,floor(N/2)),4,48). For ordinary ring topology require R>r. |
| pipe(ro,ri,h,N=32,axis=z) | Centred hollow prism, 6–128 sides. ro and ri >1e-6 and ri<ro−1e-6. Outside and bore share angular phase; e.g. min wall between flats = (ro−ri)cos(π/N). |
| revolve(profile,N=32) | 2+ (radius,z) pairs, N=6–128, open/closed meridian semantics in profiles.md. |
| extrude2d(points,z0=0,z1=1,holes=[loops]) | XY pairs, 3+ outer vertices, no repeated closing point needed. Heights are endpoints. Keep z1>z0 for predictable top tags. |
| loft(sections,N=24,t=0,align=true) | 2+ (z, list of XY pairs), N=8–128. t>1e-9 requests an inward liner. Exact corner conditions in profiles.md. |
| sheet(rows,t=.02,closed=false) | Grid of 3D points. Closed wraps columns; no resampling. |
| sweep(profile,path,closed=false,scale_end=1,twist=0) | 3+ XY pairs, 2+ rail triples (advanced mode ≤256). One ring per rail point. Taper/twist keyword-only. |
| tube(points,r=.08,N=12,closed=false) | Positive radius, 2–256 triples, 6–64 vertices/ring. No axial interpolation. Round tube uses the rail's miter joins. |
| arc_tube(center=(0,0,0),rx,rz=rx,start=−90,end=90,r=.08,N=16) | XZ elliptical path at constant Y. Start/end in degrees. N=4–128 path intervals; profile fixed at 12 sides. For high section accuracy use a sampled path and tube. |
| thread(r0,r1=1.15r0,pitch=.3r0,turns=4,N=28) | r0>1e-5, r1>r0+1e-5, pitch>1e-5, turns>.25. Z=0…pitch×turns. N=12–96 around; axial intervals clamp(ceil(8×turns),8,128). Ends fade over .35 pitch. A sampled helical solid; inspect pitch/flank profile before specifying mating hardware. |
| gear(teeth,module=1,h=1,pa=20,bore=0) | 4–200 teeth, m,h>1e-6, pa=5–45°, bore is radius. Pitch radius mz/2, outer rp+m, root max(rp−1.25m,.1rp); positive bore must be <root−1e-4. Involute tooth profile includes backlash. |
| text3d(text,height=.5,depth=.1) | At most 64 characters; height and depth >1e-5. Built-in case-insensitive 5×7 bitmap glyphs; unsupported non-space characters raise an error (A–Z, digits, space and - . _ : supported). Inspect disconnected letters/pixels and union with a base if a single part is required. |
| load(path,yup=...) | OBJ/STL/GLB or registered asset key. See mesh.md. |
| bezier(points,N=24), nurbs(points,degree=3,N=32,weights=...) | Return sampled 3D paths. See profiles.md for clamping and endpoints. |

**Placement.** Z up; X/Y/Z rotations in degrees around the world origin, matrix Rz Ry Rx. Shape-specific axis rotation first (cyl axis x = +90° Y, y = +90° X); then primitive rot, then at translation, then z0 sets the final AABB bottom. arc_tube consumes center/at in constructing its path; extrude2d consumes z0 as its lower plane. A pipeline applies left to right. Move after rotation to keep a prescribed datum stationary. To rotate about p, translate −p, rotate, translate +p. Repeated at points combine into one part, disjoint copies appended, overlapping boxes trigger CSG.

| Modifier after a mesh | Working contract |
|---|---|
| add(b), cut(b), intersect(b), at=one triple or list | See mesh.md. At adds translations to b's existing position. Empty placement list leaves the input unchanged for these ops. |
| move(x,y,z) or move(vec3), rot(rx=0,ry=0,rz=0), scale(x,y=x,z=y) | Arguments positional; printed = denotes a default, not accepted keyword syntax. A single numeric move fails (single argument is read as vector). Scale accepts negative components with abs>1e-9. All pivot at origin. |
| align(axis,mode=min,val=0), align_z0(z=0), on(base,gap=0) | AABB min/centre/max coordinate or base max Z. Placement does not test contact polygons. Use literal "center". |
| mirror(axis,union=true) | Reflect about coordinate plane through origin. false returns reflection alone. |
| array(count,step,union=true), radial(count,r=0,axis=z,union=true) | Count includes original placement; step is vec3. Axis is keyword for radial. Up to 256 total; overlapping union work bounded. False appends copies; overlaps can violate strictness. |
| bevel(edges,w,segs=1) | 1–8 segments. Special paths for prism rims and verticals, general chamfer can fall back to one segment with warning. Width is not a universal rolling-ball radius. Inspect actual profile. |
| extrude(faces,d), inset(faces,amt,depth=0) | Modify selected mesh faces. Positive and negative extrusion take different paths. A selection of adjoining triangles may differ from one polygonal cap. Inset uses face geometry; check local widths and cap winding, particularly on concave faces. |
| shell(t,open_top=true), solidify(t,offset=−1,open_top=false) | shell tries planar footprint offset then falls back to inward solidify. See deformation.md for thickness laws. |
| deform(mode,...) | bend/twist/taper: axis, angle=45, factor=.5, subdivs=0. curve: path and axis. lattice: corners. The allowlist spans all modes; unused keys may have no effect. |
| subsurf(levels=1,crease=false) | Catmull–Clark rounds and moves vertices; levels clamp 0–4, crease=true uses 55°, positive number sets angle. Estimate first pass sum of polygon corners; ×4 per later pass. |
| smooth(angle=35,weighted=true), flat() | Shading metadata; cannot increase mesh dimensional accuracy. |
| decimate(ratio=.5,faces=...), remesh(voxel_size=0), bisect(normal=(0,0,1),offset=0,clear_inner=false) | Edge collapse, volumetric rebuild, or plane clip/cap. See mesh.md. |
| unwrap(angle=45,margin=.01) | LSCM UV charts, reports utilization, stretch, inversions. Inspect UV outputs in a format carrying UVs. |
| mat(name,color,metallic=0,roughness=.5,alpha=...), color(r,g,b,a=1) | RGB[A] in [0,1]. Color also accepts one tuple. faces/tag is a material assignment filter; it matches a literal face tag, so a geometric selector such as sides can select zero faces. STL drops appearance. |
| group(path), group(path,[part names]), inst(proto,at=...,rot=...,scale=...,group=...) | Named hierarchy and prototype placement. Use scene export for assembly; a grouped or instanced assembly is not automatically a union. |
| section(part,z=0), clearance(a,b) | Return a scalar area or distance plus human-readable observation notes. |
| units(name), checkpoint(tag), rollback(tag), undo(), del(name) | Scene management in execution.md. |

Face selectors: top/bottom depend on face normal z >.7/<−.7; sides uses |nz|<.3. Use max_z/min_z etc. for centroid near box extremes and "tag:name" for provenance. Coordinate filters such as "x>2" use centroid tests. Edge selectors include vertical, horizontal, top_rim, bottom_rim, outer_rim, sharp, boundary, all. Only the simple string parser is exposed by Pipe; the Rust selector enums are broader.

Face extrusion translates the entire selected patch along the normalized sum of its unit face normals, duplicates its boundary and stitches side quads. Opposing selections can yield zero direction. An inward displacement uses a swept-pocket subtraction. Inset offsets each selected face independently. For adjacent inward unit edge normals a,b its corner shift is amount·(a+b)/(1+a·b), plus depth along the face normal. Folds and the first vanishing edge bound the allowed inset. These operations do different things to adjoining coplanar triangles; prefer a single sketched outline for a single pocket.

Mesh triangulation takes the shorter diagonal of a four-corner face, tie → 0–2. For a concave quad that diagonal can lie outside the polygon. Use triangles with prescribed connectivity on import. Larger n-gons use a projected ear-clipping path. Sharp chamfers, remeshing and subdivision can all invalidate existing feature tags; inspect tags before the next selective operation.

## Additional operating limits

| Operation | Limit or interaction from the tagged source |
|---|---|
| extrude2d | No-hole path rejects abs(Δz)≤1e-9 and abs(twice signed area)≤1e-12. Supplying holes selects a different constructor: ≤32 holes, each ≥3 points, endpoints sorted, abs(Δz)<1e-6 rejected. A hole that touches another boundary has ambiguous material there. |
| gear / thread | Gear is centred axially and its integrated bore uses 32 segments. Compute flat-to-flat clearance; choose a separate higher-resolution bore when required. Thread truncates axial ring intervals at 128, so many turns reduce resolution per pitch even if the circumferential count is high. |
| tube / sweep | tube uses Y as the reference up vector; sweep uses Z. tube performs a post-build self-intersection check. Sweeping a regular polygon can give a different angular phase from tube. |
| inset / bevel | inset requires positive finite amount, finite depth. bevel width ≤1e-7 returns original mesh, even for negative width. Positive width can clamp to fit. Fallback warnings are significant for tolerance. |
| radial / array | 1–256 instances, ≤64 overlapping CSG unions. For Z radial the base first translates by r along +X, then rotates by i·360/count about the origin. X radial offsets along +Y; Y radial offsets along +X. Do not apply both the full radius as a move and as r. |
| inst | Position list length determines copy count; scalar or triple scales must be positive, a single rotation/scale broadcasts or supply one per position. Per-prototype TRS records preserve reuse in a scene; flatten only when the delivery format requires it. |
| smooth / flat / mat | Smooth angle clamps 0–180°, weighted defaults true; flat clears smooth metadata. Changing material with a filter tests literal tags. It does not run the geometric FaceSelector parser. |
| section / align / on | World-Z section only. To inspect another plane rotate a disposable copy or intersect the exported triangles with that plane. on moves only Z. Coordinate align uses one AABB coordinate, preserving the other two. |

For rectangular or irregular polygon lofts where several critical corners have rational perimeter fractions, the least common multiple of their reduced denominators gives a suitable N if ≤128. If fractions vary by station, use the common multiple over all stations. If it exceeds the cap or fractions are irrational, use a keyed imported ring mesh. This is a mathematical criterion for vertices on the section plane; it does not bound triangulated interpolation between stations.
