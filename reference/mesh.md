# Booleans, imported meshes and measurement

**S** — forma-core/src/{boolean,mesh,spatial,import,export,remesh,invariants,units}.rs, forma-lang/src/pipeline.rs. **E** — tests/regression.py, tests/boolean_cost.py, tests/formats.py.

## Cutter design

1. Prefer an analytic void in the construction: through annulus with pipe, stepped annulus with a closed revolve, prismatic cutouts with extrude2d holes. The design then avoids a coincident cutter surface.
2. For blind recesses place the tool base at the shoulder exactly. Extend only its free end past the stock. For through holes overrun both ends. Pick overrun smaller than the distance to any protected geometry; there is no universal Boolean epsilon.
3. Build one overlapping union for a stepped pilot/counterbore, then translate that tool at disjoint centres. Use separate cuts if they yield a simpler verified model (the adapter fixtures do). Two concentric voids contribute one boundary loop per affected hole. Overlapping component meshes merely appended to an STL retain interior faces.
4. Test a representative cutter near a wall. Check components, genus and volume removed. For two separated blind counterbores a depth change affects section area without changing genus. Through holes add a handle to a single closed boundary shell. For a connected closed orientable shell χ=V−E+F=2−2g. Treat disconnected nested surfaces separately.
5. When strict fails, isolate the smallest operation; keep a no-strict copy only to locate the defect. If intended material constituents meet only at an edge or point, decide whether the design needs clearance, volumetric overlap or separate parts. Moving a functional face to silence a diagnostic changes the part.

The kernel triangulates, scales coordinates, searches triangle AABBs in BVHs, splits local candidates, classifies fragments, welds and repairs seams. An extreme size ratio has a separate normalization path. Perturbation retries can move vertices. Coincident faces are classified by orientation; near-coplanar slivers stress welding and T-junction repair. Inspect the actual step after boolean_op, even when manifold counts pass. Cost depends on candidate triangle pairs, fragment growth and repair, not just triangle count. Dense overlap can approach all pairs.

At most 512 placements. boolean_batch groups mutually AABB-disjoint cutters, at most four tools and 256 aggregate faces per group (a single tool may exceed this). It avoids grouping widely separated tiny tools. Batch intersection applies A∩B1∩B2…; build a union of tools first if you mean A∩(B1∪B2…). E: 16-sided holes in the supplied plate benchmark took median 0.0034, 0.0194, 0.1429 and 0.4955 s for 4, 16, 64 and 144 holes respectively (three release CLI processes per size on this host, no export). Measure whole-call wall time for a performance budget.

## Import, repair and export

| Format or operation | Operational consequence |
|---|---|
| OBJ | Reads vertex positions and face vertex indices including negative indices and n-gons. Texture/normal indices in imported faces are ignored by the OBJ reader. Supply explicit triangles where a warped quad or concave four-corner face needs a specific diagonal. |
| STL | Binary file length is 84+50T; each record has 12 little-endian float32s and 2 attribute bytes. ASCII also accepted. Normals are reconstructed from vertex order. STL has no unit field. Keep the datum close to the part if float32 spacing at large coordinates approaches tolerance (M: spacing about 2^(floor(log2(abs(x)))−23)). |
| Import welding | Coordinates map to integer keys round(1e5·coordinate) on each axis. Points in the same bin reuse a representative. This is not a Euclidean distance threshold: close points straddling a bin can survive. GLB conversion to model units follows import. Check small features in physical units. |
| GLB | Export in metres, Y up. Import maps (x,y,z)→(x,−z,y) for standard Y-up; explicit yup overrides metadata. Legacy forma-core 0.2/0.4 generator strings without the marker use legacy orientation. Scene import scales metres into the current unit. Inspect an asymmetric reference dimension after round trip. |
| 3MF / STEP | Unit-aware output. STEP stores faceted geometry; changing format does not recover cylinders or analytic fillets. These formats have no corresponding Pipe load reader at this tag. |
| Scene output | CLI --scene includes the assembly; without it last-modified mesh exports. For one manufactured body perform and verify the union before export. PNG/SVG are visual checks only. |
| bisect(normal,offset,clear_inner) | Normal is normalized. Default retains n·p≤offset; true reverses. Direct plane clipping and planar cap, fallback to half-space CSG. Closed inputs with genuine section loops are the dependable case. Check an annular cut did not fill the bore. |
| decimate | QEM edge collapse on triangles, ratio clamped [.05,1], explicit target ≥4, local topology and flip checks. Target is a goal. Verify key diameters, silhouette, holes, UVs and materials after reduction. |
| remesh | Voxel parity scan plus Surface Nets. For size≤1e-5 automatic h=diagonal/28; h cannot resolve finer than longest side/128. Work/memory includes a grid volume term; halving h can cost ~8× before the cap. Thin fins may vanish, small gaps may close, and creases round. For dimensioned stock prefer rebuilding an outline/feature. |

32 MiB/file and 200,000 faces on import; scene default 200,000 faces/part. An import followed by decimate cannot rescue a file already over the import limit. Reduce or split it before import. Loading alone can weld and flip a closed mesh with negative total volume. It does not reconstruct arbitrary missing walls. On damaged stock distinguish an intended opening from an accidental boundary before filling it.

## Diagnose the final artifact

- Use JSON: boundary_edges locates open seams; non_manifold_edges counts invalid incidence; non_manifold_verts detects broken vertex fans even when edge counts look fine. consistent_winding checks edge orientation. Check degenerates, signed volume, components and expected Euler characteristic. Very thin solids can fail the built-in signed-volume/surface-area^1.5 >1e-9 condition.
- section(part,z) triangulates faces, classifies vertices by z≥cut, sums oriented segment areas and lengths, heuristically joins endpoints for loop counts. Worst-case joining O(S²) in the number of segments. Closure tolerance is 1e-4 model units; the squared nearest-start search threshold is 1e-4 (linear .01). Counts can fail at small scale despite plausible area. Slice on both sides of a shoulder and away from caps. For curved parts slice in the actual design frame.
- clearance returns the closest triangle-surface distance; containment or contact within a scale-derived epsilon returns zero. Zero alone cannot distinguish touch, penetration and containment or give a penetration depth. Contact lint and visual overlays help localize the pair.
- Measure the exported triangulation. Compare actual contours in both directions with nominal contours; inspect position, radius, wall and residual separately. A correct volume can mask offsetting dimensional errors. Include off-station cuts and cap/side distinctions. The supplied adapter and duct oracles use references independent of the generator.

## Disjoint addends and Boolean recovery (E, native 0.4.5)

Start with valid, closed body and rib operands. Each rib needs positive-volume overlap with the body. When sequential additions fail, retain original coordinates and operands. Group mutually disjoint addends, then perform one body union:

    _ribs = _rib_p | add(_rib_n)
    part = _body | add(_ribs)

Two components are expected in the grouped operand. Require one in the finished part. On the flanged elbow A, the second sequential addition failed strict evaluation (NM=2, B=3). Grouping passed with unchanged geometry inputs. B passed both orders. Both grouped finished parts passed with genus 10 after nine through-holes. Reproduce with tests/elbow_order.py. For shared annular flange transitions, build a [continuous ring cycle](../recipes/ring_cycle.md) before considering Boolean retries.

## Binary STL normals and slivers

Calculate twice-area from the norm of (v1−v0) × (v2−v0) on the **exported float32 vertices promoted to float64**, without coordinate welding. Zero indicates degeneracy. Positive area can still give a long, thin triangle: record minimum area in mm² and for a shape metric use 4√3·area / sum(edge lengths squared), tending to zero for slivers. Record unit scale and any threshold. A stored normal pointing away from the unit cross product is an independent metadata fault.

    python scripts/stl_normals.py part.stl
    python scripts/stl_normals.py part.stl --out part_normals.stl

The first command audits. The second checks exact-coordinate single-shell connectivity, closed oriented vertex fans and positive signed volume, then writes a new binary STL. Audit intended geometry and possible self-intersections separately. Only mismatching 12-byte normal fields change; finite stored vectors with positive dot product are retained. This tests agreement in orientation; small angular differences from float32 export are expected. Never use tolerance welding to compute replacement normals. Positive-area slivers remain. For intentional multiple shells or cavities, this utility only audits.

## Dense swept-surface verification

Use tests/elbow_surface.py for the supplied A/B geometry. For another design replace its independent contour, world-to-section map and masks. At order m use barycentric (i,j,m−i−j)/m, 0≤i≤m, 0≤j≤m−i. Order 4 gives 15 samples/triangle including 3 strictly interior; order 2 has none. Include every actual triangular face and stream batches. Recover station from each sample, project to the local frame and measure distance to the target contour at that station. For an offset contour refine the closest parameter; the sample's polar angle need not give its nearest point.

Count samples and violations per surface and retain the worst XYZ. The elbow check classifies by nearer contour, excludes end planes and masks the specified inner rib region. Check hole positions, rib envelope, flange transitions, section completeness and topology separately. A missing face or wall cannot be excluded by nearest-contour samples alone. Increasing density improves coverage; the maximum observed is a sampled mesh-to-reference section distance. It supplies neither a continuous Hausdorff bound nor proof of zero self-intersections.
