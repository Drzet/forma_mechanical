# Select a recipe

Run Pipe files with `forma eval --strict --json --out part.stl recipes/sleeve.pipe` from the skill root, substituting the desired file. Use Python 3.10+ for the checks. Keep input and output paths distinct.

| Recipe | Change | Evidence / limits |
|---|---|---|
| [Stepped sleeve](sleeve.pipe) | Edit the closed material meridian for the bore and shoulder. To counterbore the inside, trace outside wall up, then inside wall down at the larger radius to its shoulder, step inward, descend and close. | E: faceted annular volume and genus. A Ø24×10 sleeve with Ø7 bore and Ø12×3 recess open at high Z was independently built from the instructions; its Z=8 section had OD/ID 24/12 and its Z=6 section 24/7 (vertex diameters). |
| [Counterbored plate](counterbores.pipe) | Change the pilot/counter radii, shoulder elevation and centre list once. Keep positive axial overlap within the compound tool. | E: one shell, two through holes and analytic polygon-volume removal. |
| [Registered quarter bend](bend.pipe) | Change R and inlet z. Bend isolated centred arc-only stock of length πR/2; rotate about Y by +45° then translate by (R(1−1/√2),0,z0+R/√2). | E: expected endpoint extents. This recipe tests a centred symmetric square bar. |
| [Offset flanged reducer A](adapter_A.pipe), [B](adapter_B.pipe) | Parametric ring() and positions() macros build stepped flanges, offset passage and bolt circles. Same-elevation nested rings produce shoulders. Explicit centred bore loft extends through both ends. | E: 110 and 138 independent STL cuts respectively. Sequential recess cuts work on these particular variants. |
| [Changing profile through a circular bend](curved_duct.py) | Run `python recipes/curved_duct.py /absolute/path/to/forma duct.stl`. Function build accepts inlet/outlet inner width, height, corner radius, wall, bend, axial and corner subdivisions. Positive section x points toward the bend centre. | E: default R60, 90°, inner sections 20×14 R3 → 28×18 R5, wall 2 mm, 48 intervals, eight chords/quarter corner. Indexed rings solve independent inner/outer registration. Max discrete contour distance 0.04378 mm and max error of minimum wall 0.00994 mm in 50 off-station cuts. Revalidate different parameters. |

For one continuous flange–body–lumen topology, adaptive grid and disjoint ribs, use the [flanged elbow recipe](ring_cycle.md) and its [generator](flanged_elbow.py).

**Curved duct derivation (M).** Linearly interpolate inner width, height and fillet radius in centreline angle. For the outer rounded rectangle increase width and height by 2t and radius by t. Corresponding arc centres therefore coincide. World positions at angle φ are (R−(R−x)cosφ,y,(R−x)sinφ). Stitch inner and outer rings with opposite winding, cap the two annular rims, explicitly triangulate. Corners remain indexed even if edge lengths change. The OBJ is intermediate; Forma imports it, checks it strictly and writes the final STL. The 0.05 mm test is a sampled result for this fixture. It is not a continuous Hausdorff bound or a claim about the earlier user's different morph law.

## Repeat verification

- `python tests/regression.py /path/to/forma` — strict CLI, analytic dimensions, expected rejections, known bugs and workaround.
- `python tests/formats.py /absolute/path/to/forma` — format, orientation and scale checks.
- `python tests/mcp_state.py /absolute/path/to/forma-mcp` — transactional behaviour. For the tagged JS host substitute `node /absolute/path/to/bin/forma-mcp.mjs`.
- `python tests/duct_sections.py duct.stl` — default generated geometry; requires numpy, scipy, networkx, trimesh and shapely ≥2. Uses independent buffered rectangles and plane intersections.
- Export both adapter scripts to a directory as adapter_A.stl and adapter_B.stl. Run `python tests/adapter_sections.py DIRECTORY` with the same Python dependencies. It checks full STL, holes, winding, centres, volume and shoulders.
- `python tests/boolean_cost.py /path/to/forma` — verified 4–144-hole benchmark, median process time.
- `python tests/upstream_cases.py /path/to/forma /path/to/tagged-checkout` — 100 original benchmark scripts, numpy required. Runs initial models through the release CLI and checks strict evaluation; these are smoke tests.
