# Provenance and verification boundary

Target: wrong-nebula/forma tag v0.4.5, commit afa9ca56b33616542f741b6ebda256ad27cc92d1. Source references below use this commit. The native x86_64-musl release archive SHA-256 matched the published a4c382c4588bb89127f3a5661ea2afa042b1fc3ac605b951d950fda4316863ef. Extracted CLI f746dc80c35120c52539c4c85950b7e877a770a447d2eabd75e1937aa2159e31 reported 0.4.5. The uploaded x86_64 CLI 0edaa58a86f8d815414d5b90df91d7ba19ef2a1a127559360f049df1b878e1da reported 0.4.4. Only comparison controls use that binary.

**S** means read in tagged implementation. **E** means observed on the identified executable/host with the stated inputs. **M** is a deduction with assumptions stated. **H** includes unverified historical reports. Limits in native code may occur before or after a language-level clamp. A smoke evaluation establishes acceptance for its input; it does not establish dimensional accuracy.

| Surface examined | Where to resolve an ambiguity |
|---|---|
| Parser / evaluator, grammar | [Pipe](https://github.com/wrong-nebula/forma/blob/afa9ca56b33616542f741b6ebda256ad27cc92d1/crates/forma-lang/src/pipeline.rs), [compact](https://github.com/wrong-nebula/forma/blob/afa9ca56b33616542f741b6ebda256ad27cc92d1/crates/forma-lang/src/compact.rs), [GBNF](https://github.com/wrong-nebula/forma/tree/v0.4.5/grammar). Check allowlists, positional count and dispatch before assuming that a Rust option is exposed. |
| Geometry kernel | [Core](https://github.com/wrong-nebula/forma/tree/v0.4.5/crates/forma-core/src). Search symbols in [operation source index](source-index.md). |
| Native command and persistence | [CLI](https://github.com/wrong-nebula/forma/tree/v0.4.5/crates/forma-cli), [MCP](https://github.com/wrong-nebula/forma/tree/v0.4.5/crates/forma-mcp). Native server built from pinned Cargo.lock. |
| Alternate entry points | [WASM and JS](https://github.com/wrong-nebula/forma/tree/v0.4.5/bin), [HTTP](https://github.com/wrong-nebula/forma/tree/v0.4.5/crates/forma-server), [JS library](https://github.com/wrong-nebula/forma/tree/v0.4.5/lib), [sandbox](https://github.com/wrong-nebula/forma/tree/v0.4.5/sandbox). Agreement of the tested MCP transactions does not establish all-host bitwise parity. |
| Existing official documentation | [Upstream agent skill](official/upstream-skill.md), [agent guidance](official/upstream-agents.md) preserved verbatim, with [license](official/LICENSE). Executable spec dumps live in the same directory. [Versioned manual, tutorials and API](https://github.com/wrong-nebula/forma/tree/v0.4.5/docs). |
| Examples and tests | [Bench models](https://github.com/wrong-nebula/forma/tree/v0.4.5/bench), [notebooks](https://github.com/wrong-nebula/forma/tree/v0.4.5/notebooks), [kernel tests](https://github.com/wrong-nebula/forma/tree/v0.4.5/crates/forma-core/tests), [language tests](https://github.com/wrong-nebula/forma/tree/v0.4.5/crates/forma-lang/tests), [print integration fixtures](https://github.com/wrong-nebula/forma/tree/v0.4.5/tests/e2e). Print-side material and process research is separate from general mesh behaviour. |
| Known issues | [Issue index](issues.md), with target reproductions distinguished from reports. |
| Prior local work | Reconciled 15 records from lessons.jsonl, elbow notes and the two flanged-adapter reference models. The prior stl_verify.py imports adapter_generator.VARIANTS; treat it as a matched verifier for that submission. The bundled adapter_sections.py checks the supplied reference models against a separate specification. No prior files need changing. |

Reproduction commands are in [the recipe index](../recipes/index.md). The target workspace Rust suites passed 253 tests with zero failures and zero ignored. The release CLI accepted all 100 tagged initial benchmark scripts in strict mode. The custom tests cover numerical counterexamples, selected kernels, import/export and persistent state. The coverage does not certify every possible parameter combination or local-model performance.

## Print-side suite and startup budget

The tagged forma-print E2E suite passed 213 of 222 checks after building release binaries and making its tokenizer available. Nine size, efficiency, schema-token or composite checks failed. The native tool list measured 894 o200k tokens against that suite’s <800 target. The WASM measured 1,202,538 bytes and the local release CLI 3,304,440 bytes against older size budgets. These assertions are separate from the geometry regressions. Reproduce with `python tests/e2e/run_e2e.py --json` in the upstream checkout after building its tools.

- T1-13-4 — Core forma-mcp tools/list stays < 800 o200k tokens
- T2-12-2 — bench_efficiency.py outputs structured JSON or tabular metrics
- T2-12-5 — bench_efficiency.py deterministic output keys across repeated runs
- T2-13-3 — Core forma & forma-mcp release binary sizes match baseline (0 bloat)
- T2-13-4 — wasm/forma.wasm size matches baseline (< 800 KB, 0 bloat)
- T3-11 — bench_efficiency.py metrics align with efficiency_justification.md
- T3-12 — Full core zero-bloat workflow (cargo test + release build + token count + binary sizes)
- T4-04 — Efficiency benchmark JSON reproducibility & invariant verification
- T4-05 — Dual MCP token-budget, tool list, release/WASM baseline parity & workspace isolation

## Flanged elbow A/B (2026-12-06)

Inputs: experienced.zip (elbow_adapter.py, elbow_A/B.pipe, six OBJ files and two final STLs); independent forma_experienced_audit.zip (audit_surface.py, verify_duct.py, surface.jsonl). The bundled generator preserves the audited dimensions and ring geometry. It leaves native exports raw for independent inspection. Commands from skill root:

    python tests/elbow_order.py /absolute/path/to/native/forma
    python recipes/flanged_elbow.py --variant B --out build --forma /absolute/path/to/native/forma
    python tests/elbow_surface.py build/elbow_B.stl B

E: native 0.4.5 replay on Linux with the supplied geometry. Grouped ribs passed both variants; A sequential failed on its second add, B sequential passed. Before hole cuts the continuous body has genus 1. Both finished grouped outputs are one genus-10 shell. Minimum positive triangle areas: A 5.82e−8, B 2.29e−8 mm². On raw exports 0/1 stored normals respectively opposed winding. Both supplied final STLs already had 0 opposing normals. Repairing normal metadata preserves the slivers.

| Grouped STL | Facets | Inner samples / maximum mm | Outer samples / maximum mm |
|---|---:|---:|---:|
| A | 70,954 | 471,012 / 0.0232541 | 475,673 / 0.0259482 |
| B | 73,932 | 487,221 / 0.0217065 | 494,797 / 0.0238946 |

All 1,928,703 retained order-4 samples passed 0.05 mm. Masks, metric and blind spots are documented in reference/mesh.md. The earlier adapter section results concern different geometry.
