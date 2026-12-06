# Forma v0.4.5

- Use Forma for final mesh generation/export. Save the complete script. A CLI eval starts a fresh scene. In MCP reuse named parts and numeric scalars only across evals. Define lists and macros with their consumers.
- Choose extrude2d for exact planar corners, revolve with a repeated first point for a stepped annular section, sweep for a rigid section on a rail. For prescribed changing vertices and independent walls, generate indexed rings and load their OBJ.
- Compute polygon chord error before choosing segment counts. Loft always redistributes samples by perimeter and clamps at 128. align=false disables cyclic shifts only.
- Specify datum, rotation and translation separately. Inspect the final AABB. Distinguish section-normal wall, 3D-normal wall and radial wall.
- Extend through-cutters beyond stock. Verify shoulder planes and holes above and below each transition. Keep a counterbore and its pilot concentric by construction.
- Check strict JSON plus exported sections, corner positions, winding, components and volume. A successful eval, a preview and a correct bounding box each leave dimensional errors possible.
- For stepped flanges on a prescribed lumen, use the closed ring-cycle recipe. Group disjoint ribs before retrying a failed union. Measure exported triangle interiors on both duct walls.
