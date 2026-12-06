# Known issue index

Reports returned by the upstream issue tracker. E applies to the tagged fixture only. Other rows are H for applicability to this tag, regardless of issue status. Search titles by operation.

| Issue | Reported observation | Target replay |
|---|---|---|
| [#210](https://github.com/wrong-nebula/forma/issues/210) | `sin`, `cos` and `atan2` give different last bits in the native and WASM builds | H |
| [#196](https://github.com/wrong-nebula/forma/issues/196) | Heavy production meshes over MCP: hard-coded import limits, observe() diagnostics dominate wall time, bisect cap on open meshes | H |
| [#193](https://github.com/wrong-nebula/forma/issues/193) | Many-cutter booleans scale super-linearly: 400-hole plate takes 3–11 s (0.16 s in manifold-rust); data for #190 | H |
| [#191](https://github.com/wrong-nebula/forma/issues/191) | Size and token budgets: all three are over on `main`, and CI does not check them | H |
| [#190](https://github.com/wrong-nebula/forma/issues/190) | Boolean fuzz: 64 of 800 axis-aligned box cases fail (21 rejected as non-manifold, 42 with volume drift) | E — tests/regression.py |
| [#189](https://github.com/wrong-nebula/forma/issues/189) | Native eval --json returns no JSON when a render write fails | H |
| [#188](https://github.com/wrong-nebula/forma/issues/188) | SVG drawings leave out the outlines of spheres and cylinders | H |
| [#187](https://github.com/wrong-nebula/forma/issues/187) | GLB round trip colors an unassigned part red | H |
| [#186](https://github.com/wrong-nebula/forma/issues/186) | section() counts one circle as 64 loops when the model uses metres | E — tests/regression.py |
| [#185](https://github.com/wrong-nebula/forma/issues/185) | features() misses symmetry and reports a wall twice as thick | H |
| [#184](https://github.com/wrong-nebula/forma/issues/184) | Extruding a polygon with a valid hole fails strict mode | E — tests/regression.py |
| [#183](https://github.com/wrong-nebula/forma/issues/183) | GLB export folds part of a concave four-corner face | H |
| [#173](https://github.com/wrong-nebula/forma/issues/173) | fix(core): bevel drops existing per-face material assignments | H |
| [#172](https://github.com/wrong-nebula/forma/issues/172) | fix(lang): mat() ignores the sides and all face selectors | H |
| [#171](https://github.com/wrong-nebula/forma/issues/171) | fix(mcp): preview success text reports the requested size after clamping | H |
| [#170](https://github.com/wrong-nebula/forma/issues/170) | fix(docs): SKILL.md CLI example splits --render and --draw into Bash commands | H |
| [#169](https://github.com/wrong-nebula/forma/issues/169) | fix(docs): document fused export and inspection arguments in the MCP API reference | H |
| [#168](https://github.com/wrong-nebula/forma/issues/168) | fix(mcp): report a stale preview after a PNG write fails in the npm server | H |
| [#167](https://github.com/wrong-nebula/forma/issues/167) | Field report: two game assets rebuilt from bpy scripts, and what kept Blender in the pipeline (UVs, vertex attributes, language) | H |
| [#161](https://github.com/wrong-nebula/forma/issues/161) | cut() of a valid loft from a box is non-manifold for one orientation; the reflected equivalent passes | H |
| [#158](https://github.com/wrong-nebula/forma/issues/158) | Suggestion: rewrite in bend 2 | H |
| [#146](https://github.com/wrong-nebula/forma/issues/146) | Polish: vol printed as 0.000 for mm-scale parts, `bevel(all, segs>1)` degrades, ISO wireframe lacks hidden-line removal | H |
| [#145](https://github.com/wrong-nebula/forma/issues/145) | Bug: intermittent `failed printing to stdout: Broken pipe` panic when piped to `head` | H |
| [#144](https://github.com/wrong-nebula/forma/issues/144) | Bug: MCP `tx{action:"rollback"}` without tag fails with `unknown checkpoint 'default'` | H |
| [#143](https://github.com/wrong-nebula/forma/issues/143) | Bug: contact-graph NEAR_GAP window is absolute (~1e-5 m) and never fires on mm/in parts; DISJOINT never emitted | H |
| [#142](https://github.com/wrong-nebula/forma/issues/142) | Bug: `clearance()` reports INTERSECTING on flush face contact while `lint` reports FlushContact | H |
| [#141](https://github.com/wrong-nebula/forma/issues/141) | Bug: `--render --view iso` mirrors the mesh (chiral flip); SVG isometric is correct | H |
| [#140](https://github.com/wrong-nebula/forma/issues/140) | Feature request: turntable / camera-path frame sequence export | H |
| [#135](https://github.com/wrong-nebula/forma/issues/135) | Smooth blending for organic shapes (characters, creatures, figures) | H |
| [#132](https://github.com/wrong-nebula/forma/issues/132) | Proposal: assert statements in Forma-Pipe (craftsmanship item 2, phase 1) | H |
| [#130](https://github.com/wrong-nebula/forma/issues/130) | `remesh()` turns a watertight sphere + tube union into a non-manifold mesh | H |
| [#129](https://github.com/wrong-nebula/forma/issues/129) | `bevel(outer_rim)` fails with "self-intersecting surface" on a disc that has a hole | H |
| [#127](https://github.com/wrong-nebula/forma/issues/127) | `cut()`: two far-apart sphere cuts on a hollow sphere produce a non-manifold result | H |
| [#117](https://github.com/wrong-nebula/forma/issues/117) | README quickstart (native build) references script.forma, which is not in the repo | H |
| [#116](https://github.com/wrong-nebula/forma/issues/116) | Union of crossing box beams (a lattice mast): --strict rejects a valid-looking solid at 40 beams, and 148 beams end non-manifold after 110 s | H |
| [#114](https://github.com/wrong-nebula/forma/issues/114) | 15.3ms Forma-Pipe Eval, 900-Token forma-3d-mcp & Zero-Import workerd WASM Guide on BuildRun (wrong-nebula/forma) | H |
| [#113](https://github.com/wrong-nebula/forma/issues/113) | export(glb): unconditional fallback triplanar_uv splits smooth vertices across 45° normal boundaries (inflates V/T and GLB size) | H |
| [#104](https://github.com/wrong-nebula/forma/issues/104) | Boolean leaves open or non-manifold solids: holes drilled one after another, and faceted rounds intersected | H |
| [#103](https://github.com/wrong-nebula/forma/issues/103) | fix(docs): agent skill index undercounts smoke-tested recipes | H |
| [#102](https://github.com/wrong-nebula/forma/issues/102) | fix(npm): documentation links in the packaged llms.txt do not resolve | H |
| [#96](https://github.com/wrong-nebula/forma/issues/96) | A part named `pi` cannot be referenced, and `result = all` succeeds without making a part, so the previous part is exported | H |
| [#95](https://github.com/wrong-nebula/forma/issues/95) | CLI: add a flag that disables filesystem access for `load()` / `import()` | H |
| [#94](https://github.com/wrong-nebula/forma/issues/94) | `bevel(all)` and `bevel(sharp)` write faces in a different order on every run, and `unwrap()` after them changes the UVs | H |
| [#93](https://github.com/wrong-nebula/forma/issues/93) | `shell(t, open_top=true)` returns a sealed hollow in 2 pieces on a sphere or horizontal cylinder, and `--strict` passes | H |
| [#87](https://github.com/wrong-nebula/forma/issues/87) | Proposal: crates/forma-ue (Milestone #3: UE 5.4+ .glb & .usda asset pipeline) | H |
| [#84](https://github.com/wrong-nebula/forma/issues/84) | CLI: strict invariant failures exit 1, not the documented 3 (exit 3 looks unreachable) | H |
| [#83](https://github.com/wrong-nebula/forma/issues/83) | subsurf(levels) and bevel(w) clamp out-of-range values silently (loft/sphere segs warn) | H |
| [#82](https://github.com/wrong-nebula/forma/issues/82) | mat(color=) is sRGB in the PNG preview but written as linear baseColorFactor in GLB: models import lighter than previewed | H |
| [#81](https://github.com/wrong-nebula/forma/issues/81) | remesh() shifts the part by up to half a voxel in -Y and -Z (X stays centred) | H |
| [#80](https://github.com/wrong-nebula/forma/issues/80) | add() of a cone onto a subsurfed loft leaves a hole or a flipped triangle; the mirror-image placement passes | H |
| [#78](https://github.com/wrong-nebula/forma/issues/78) | Twisted loft at higher resolution: shell refuses walls thicker than section spacing, loft−loft cut fails for some N/SUB | H |
| [#73](https://github.com/wrong-nebula/forma/issues/73) | Field report: a real room rebuilt from a LiDAR survey, then rendered in Blender Cycles next to a bpy build | H |
| [#71](https://github.com/wrong-nebula/forma/issues/71) | sweep shrinks and skews the profile at path corners (tangent is next - prev, no mitre stretch) | H |
| [#68](https://github.com/wrong-nebula/forma/issues/68) | Feature request: non-boolean multi-material mesh merge and parent-child glTF node hierarchy | H |
| [#67](https://github.com/wrong-nebula/forma/issues/67) | Feature request: world-scale box/triplanar UV projection for tiling PBR materials | H |
| [#66](https://github.com/wrong-nebula/forma/issues/66) | Feature request: 3D extruded text primitive (e.g. text("LABEL", height=, depth=)) | H |
| [#65](https://github.com/wrong-nebula/forma/issues/65) | Feature request: glTF vertex color (COLOR_0) export / baked directional shading | H |
| [#64](https://github.com/wrong-nebula/forma/issues/64) | Feature request: optional welded/indexed vertex export for GLB | H |
| [#63](https://github.com/wrong-nebula/forma/issues/63) | Feature request: allow excluding intermediate/helper variables from --scene GLB export | H |
| [#58](https://github.com/wrong-nebula/forma/issues/58) | PNG preview (MCP export / CLI --render) renders only the last part, not the assembly | H |
| [#57](https://github.com/wrong-nebula/forma/issues/57) | MCP export(scene=true) writes GLB bytes to a .png path and reports OK | H |
| [#43](https://github.com/wrong-nebula/forma/issues/43) | Feature request: Prebuilt Linux binaries and AUR package | H |
| [#42](https://github.com/wrong-nebula/forma/issues/42) | tube pinches at every bend: interior rings are not scaled by 1/cos(θ/2) (mitre joint) | H |
| [#35](https://github.com/wrong-nebula/forma/issues/35) | bevel(vertical) after cutting a hole damages the hole, and --strict reports OK (segs also ignored) | H |
| [#34](https://github.com/wrong-nebula/forma/issues/34) | shell() drops or misplaces walls on parts with a notch or hole, and --strict reports OK | H |
| [#26](https://github.com/wrong-nebula/forma/issues/26) | text3d silently blanks unsupported glyphs; revolve accepts negative radii | H |
| [#25](https://github.com/wrong-nebula/forma/issues/25) | inset(amt) moves vertices by a clamped centroid fraction: border is neither amt nor uniform | H |
| [#24](https://github.com/wrong-nebula/forma/issues/24) | --strict misses single-shell self-intersection (negative extrude, tube with repeated/closing points) | H |
| [#23](https://github.com/wrong-nebula/forma/issues/23) | cut silently does nothing at large part/cutter size ratios (~1e4), strict reports OK | H |
| [#17](https://github.com/wrong-nebula/forma/issues/17) | has_overlapping_components is O(shells²) and runs on every eval: one imported mesh can take ~20 min | H |
| [#15](https://github.com/wrong-nebula/forma/issues/15) | Proposal: add a contributor framework (CONTRIBUTING, ROADMAP, milestones) so others can pick up features | H |
| [#12](https://github.com/wrong-nebula/forma/issues/12) | README figures: binary size, peak RAM, "B-rep" wording | H |
| [#11](https://github.com/wrong-nebula/forma/issues/11) | Subtracting one loft from another fails as the section count grows | H |
| [#10](https://github.com/wrong-nebula/forma/issues/10) | shell(open_top=true) on a loft returns wrong topology (genus 5) and passes --strict | H |
| [#9](https://github.com/wrong-nebula/forma/issues/9) | loft silently clamps segs to 48 | H |
| [#8](https://github.com/wrong-nebula/forma/issues/8) | Batch cut(..., at=[...]) produces non-manifold result with 8+ holes in a row | H |
| [#5](https://github.com/wrong-nebula/forma/issues/5) | Non-manifold result from multiple shallow cuts breaking through a curved rim (single cut passes) | H |
| [#2](https://github.com/wrong-nebula/forma/issues/2) | Unknown kwargs are silently ignored; documented pattern_radial(r=) has no effect | H |
| [#1](https://github.com/wrong-nebula/forma/issues/1) | --strict passes self-intersecting pattern output (union=false default) and zero-volume primitives | H |
