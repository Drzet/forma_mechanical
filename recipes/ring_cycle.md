# Continuous flange, duct and lumen

Use a closed ring cycle for a through-lumen with stepped ends and known section correspondence. Place mounting holes and local ribs afterwards. Use separate loops or split into patches for branching bores, nonnested end contours, or profiles with no one-to-one correspondence. For a constant section use the simpler profile operations.

Run from the skill root with Python 3.10+ and native Forma 0.4.5:

    python recipes/flanged_elbow.py --variant A --out build --forma /absolute/path/to/forma
    python tests/elbow_surface.py build/elbow_A.stl A

On the tested Windows installation pass `--forma "$HOME\Tools\Forma\forma.exe"` in PowerShell. NumPy is required for surface and STL checks. See [Boolean recovery and normal repair](../reference/mesh.md).

## Ring walk

1. Define orthonormal station frames with e1 × e2 pointing downstream. Generate all profiles CCW in that frame. Store full opening sizes in configuration and halve once when computing radii or half-extents.
2. Walk the ring list: inlet flange bottom OD → top OD → body OD at the same plane → all exterior stations → extension OD → outlet flange near OD → far OD → far bore → near bore → return along lumen stations → inlet bottom bore. Close to the **original first ring indices**. Equal-plane nested rings create annular shoulders. Eliminate any consecutive geometrically identical rings.
3. For each pair P,Q and each index j let k=(j+1) mod N. Emit triangles (Pj,Pk,Qk), (Pj,Qk,Qj). Reverse station order on the lumen, keeping angular order the same. Require two opposite edge uses, one vertex fan, expected components, positive volume and nonintersecting strips. A plain unperforated through-duct has genus 1. Disk caps would seal the openings.
4. Write 1-based indexed OBJ. Import and finish under strict evaluation. Verify the final STL after all CSG.

## Shared angular grid

Use polar indexing for star-shaped sections about an interior origin. A quarter-arc around a fillet centre and polar angle around a section centre are different parameters.

- Seed full-turn angles from the largest concentric circular boundary. For circle radius r and budget 0 < e < r use max chord angle h = 2 acos(1−e/r), N ≥ ceil(2π/h). For an off-centre fillet use ceil((π/2)/h) quarter-arc intervals about **its own centre**, then map each sample to atan2(y,x) about the section origin. Mirror into four quadrants for symmetric profiles. Include tangent transitions, datums and every section's mandatory corners.
- Sort the union modulo 2π and check the wrap-around gap. Merge redundant angles only if the post-merge chords still meet budget. Keep distinct design corners, including close pairs. The fixture uses a 0.002 rad merge distance and then checks sampled contours. It is a fixture tuning value.
- Evaluate every section on this same grid. For the benchmark morph use ρ(u,θ)=(1−u)ρ_in(θ)+uρ_out(θ). Compute outer boundary along the outward in-plane unit normal. A two-neighbour secant approximates the tangent on smooth portions; use analytic tangents at tight curvature and explicit joins at sharp corners.
- For general morphs test intermediate stations and inner/outer chord interiors. Bisect offending angular intervals **globally** to retain correspondence. Refine longitudinal stations separately if error is between rings. For a circular trajectory with fixed section the furthest swept radius controls axial sagitta. For varying sections verify the triangulated surface. Ring bridging costs O(NK) for N angles and K rings.

Example A/B use 200/208 angles and 80 bend intervals; their unperforated bodies have 68,000/70,720 triangles. These are measured choices for these dimensions. The generator's section precheck samples six morph fractions. Use the exported-triangle check for the bend.
