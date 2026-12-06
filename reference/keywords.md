# Parser keyword lookup (S)

Exact v0.4.5 allowlists from crates/forma-lang/src/pipeline.rs. A keyword accepted by the parser can still be irrelevant to a specific mode. See operations.md for positional order.

## Function form

| Names | Accepted keys |
|---|---|
| sqrt / sin / cos / tan / asin / acos / atan / abs / deg / rad | x |
| atan2 | y, x |
| bezier | points, pts, segs, segments |
| nurbs / bspline | points, pts, degree, deg, segs, segments, weights |
| clearance | a, b |
| section | part, p, z |
| checkpoint / rollback / del / remove | name, tag |
| group | path, name, parts, children |
| inst / instance | part, mesh, proto, at, pos, rot, rotate, scale, group, parent, name |
| units / unit | name, unit |
| undo | positional only |
| box | sx, x, w, width, sy, y, d, depth, sz, z, h, height, rot, rotate, at, center, z0 |
| cyl / cylinder / prism | r, radius, h, height, len, length, segs, segments, sides, axis, rot, rotate, at, center, z0 |
| cone / frustum | r0, r_bot, r_bottom, r1, r_top, h, height, segs, segments, axis, rot, rotate, at, center, z0 |
| sphere | r, radius, segs, segments, rot, rotate, at, center, z0 |
| torus | R, major, r, minor, segs, segments, rot, rotate, at, center, z0 |
| revolve | profile, points, pts, segs, segments, rot, rotate, at, center, z0 |
| arc_tube | center, at, rx, r_x, rz, r_z, start, start_deg, a0, end, end_deg, a1, r, tube_r, radius, segs, segments, arc_segs, rot, rotate, z0 |
| tube | points, pts, r, radius, segs, segments, closed, rot, rotate, at, center, z0 |
| extrude2d | points, pts, z0, z1, holes, rot, rotate, at, center |
| pipe / hollow_cyl | r_out, ro, outer, r, r_in, ri, inner, h, height, len, length, segs, segments, axis, rot, rotate, at, center, z0 |
| loft | sections, profiles, segs, segments, thickness, t, wall, align, rot, rotate, at, center, z0 |
| sheet | rows, grid, points, pts, thickness, t, wall, wrap_u, closed, rot, rotate, at, center, z0 |
| thread / helix | r_minor, r_min, r_in, r0, r, r_major, r_maj, r_out, r1, pitch, p, turns, n, segs, segments, rot, rotate, at, center, z0 |
| sweep | profile, path, closed, scale_end, taper, twist, twist_deg, rot, rotate, at, center, z0 |
| text3d / text | text, size, h, height, depth, d, t, rot, rotate, at, center, z0 |
| gear | teeth, z, n, module, m, h, height, pressure_angle, pa, bore, bore_r, rot, rotate, at, center, z0 |
| load / import | path, file, yup, rot, rotate, at, center, z0 |

## Pipeline form

| Names | Accepted keys |
|---|---|
| add / union / cut / sub / diff / intersect | other, at |
| bevel | edges, w, width, r, radius, segs, segments |
| shell | t, thickness, wall, open_top |
| extrude | faces, dist, d |
| inset | faces, amt, amount, depth |
| subsurf / subdiv | levels, level, n, crease |
| move / translate / rot / rotate / scale / align_z0 / flat | positional only |
| color | alpha, opacity, a, faces, tag |
| align | axis, mode, val, to |
| on / place_on | base, gap |
| mat / material | name, color, metallic, m, roughness, r, alpha, opacity, a, emissive, emissive_strength, transmission, ior, double_sided, faces, tag |
| mirror | axis, union |
| pattern_linear / array | count, n, step, union |
| pattern_radial / radial | count, n, r, radius, axis, union |
| decimate / lod | ratio, faces, target_faces |
| smooth | angle, weighted |
| solidify | t, thickness, offset, open_top |
| deform | mode, axis, path, corners, angle, factor, subdivs |
| unwrap / uv | angle, margin |
| remesh | voxel_size, size |
| bisect | normal, offset, clear_inner |
| group | path, name |
