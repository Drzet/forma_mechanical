---
name: forma-mechanical
description: Construct, inspect and verify dimensioned mechanical solids and STL meshes with Forma v0.4.5. Use for Forma-Pipe, lofts, sweeps, curved ducts, offsets, CSG, mesh repair, and stateful Forma MCP work.
---
# Forma mechanical modelling

Check the supplied executable with `forma --version`. Use its CLI directly when no Forma MCP tools are registered. Use the uploaded executable for production when requested. Record any version mismatch.

1. Write down datums, section planes, critical dimensions and tolerances. Select one construction below.
2. Build one canonical Pipe file in millimetres. Put temporary meshes in underscore bindings. End with the deliverable mesh.
3. Run `forma eval --strict --json --out part.stl model.pipe`. Check warnings, expected component count, volume and bounds. Measure critical features on the exported triangles.
4. For an unexpected result consult the relevant entry below before varying parameters.

| Requirement | Read |
|---|---|
| Syntax, defaults, accepted aliases, selectors | [operation catalogue](reference/operations.md) |
| Corners, rails, sheets, revolved bores | [profiles](reference/profiles.md) |
| Bends, frame control, wall thickness | [deformation and offsets](reference/deformation.md) |
| Repeated holes, Boolean failures, STL normals, slivers and triangle-interior checks | [mesh workflow](reference/mesh.md) |
| Continuous flanges, rib unions, adaptive angular grid | [ring-cycle recipe](recipes/ring_cycle.md) |
| CLI, MCP scope, macros, rollback | [execution](reference/execution.md) |
| Model to adapt or test to run | [recipes](recipes/index.md) |
| Conflicting evidence or upstream issue | [limitations](LIMITATIONS.md), [evidence and upstream references](reference/evidence.md) |

**Learning from execution**

| After completing or abandoning a task:
| Identify newly discovered behaviour, limitations and successful workarounds.
| Check against existing lessons and references.
| Retain only novel, transferable knowledge supported by evidence.
| Create a minimal reproducible regression test where practical.
| Produce proposed additions using the existing lessons.jsonl schema and identify affected reference files.
| Do not modify the installed skill without explicit approval. Save proposed updates in the working directory.

Skip this step if no new knowledge was acquired.

Use [AGENTS.md](AGENTS.md) for short project instructions. Retrieve individual records from lessons.jsonl by operation. S = tagged source, E = executable observation, M = mathematical deduction, H = unverified report.
