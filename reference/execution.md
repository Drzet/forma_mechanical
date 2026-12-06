# Script and session behaviour

**S** — forma-lang/src/{pipeline,compact,lib}.rs, forma-mcp/src/main.rs, forma-core/src/scene.rs. **E** — tests/mcp_state.py on native and bundled WASM MCP, tests/regression.py on release CLI.

| Task | Use |
|---|---|
| One reproducible model | `forma eval --strict --json --out part.stl model.pipe`. One process, one fresh scene. CLI return 0 success, 1 script/I/O/export error, 2 argument error, 3 strict failure. Handle exit status, then JSON if available. |
| Existing active MCP session | eval(code=…,strict=true); inspect(part="name") for details; tx(action="checkpoint",tag="baseline"); tx(action="rollback",tag="baseline"). These are tool argument descriptions, not Pipe calls. |
| Need compact grammar | `forma spec` or `forma spec --topic curves`. For the line-oriented alternate dialect use `forma spec --dialect compact` and `forma eval --dialect compact`. The native scripts here use Pipe. |
| Debug a multi-part export | Keep public part names meaningful and use --scene or MCP scene=true intentionally. Put a single delivery mesh in the last assignment. A standalone expression after a named mesh need not change the export target. |
| Import a local file | Native CLI resolves relative to process working directory. Run there or pass the absolute filename. --no-fs disables disk load; --allow-import-dir constrains canonical paths. Browser/WASM and server transports can use registered assets; filesystem availability depends on host. |

**Scope.** Mesh assignments without leading underscore enter the scene. Public finite numeric assignments persist in scene scalars. Lists, strings, booleans, macros and underscore locals live in the evaluator. Unbound bare symbols can be used as selector strings; when a list name fails in a later call the error can be a type mismatch. A named checkpoint saves parts, scalars, units and last-modified metadata; cloning mesh references avoids copying every vertex, but copying maps costs with scene size. Undo history bounded at 64, named checkpoints also bounded at 64. Reset starts a fresh scene.

**Transactions.** eval_script takes a savepoint before parsing/evaluation. Strict/script failure restores scene and history, including mutations earlier in that call. A successful eval followed by a failed fused export is different: geometry has committed, and an earlier output file can already exist. The native and WASM tests deliberately fail the second output, inspect the surviving part, verify the first STL, and undo. For a multi-file delivery, export to a staging directory and check all outputs before handing them over.

**Grammar.** Use public numeric bindings for parameters, `def ring(r)=[(r*cos(2*pi*i/n),r*sin(2*pi*i/n)) for i in range(n)]` within the same script. Trig takes radians; rot, twist and bend take degrees. Defaults in def are evaluated when the call binds arguments; macro parameters temporarily shadow caller names, then restore them. Use comprehension range with whole start/stop/step, stop excluded; no zero step. Limits: 512 iterations per comprehension, 8,192 total steps, 128 expression depth, 16 macro depth, 2,048 macro calls. Model counts are finite whole numbers ≥0 and ≤1e9 before per-operation limits. Numeric zero/nonzero also converts to false/true in boolean positions. Prefer explicit booleans.

Use host-generated point arrays for dense station sets; keep the script or OBJ alongside the design inputs. Avoid spending the model context on thousands of coordinate literals. A large generator is unnecessary for an analytic meridian, a prismatic pocket or a simple bolt circle.

The tagged compact evaluator is line-oriented. Example: `units mm`, then `new body box 10 8 4`, then `sub body cyl 2 6 32` (three lines). It calls kernels directly; constructor options and validation do not share the Pipe argument parser. The compact commands cover box/cyl/cone/sph/tor/rev/arc/tube/ext2 and simple edits. Use Pipe for arbitrary lofts, sheets, advanced deformations, macros and list comprehensions. Scene default is 4,096 statements. See the preserved versioned spec in reference/official/compact.txt.
