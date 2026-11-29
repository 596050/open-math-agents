# Exact-body harness readiness

The final candidate after the authorized binder precaution has SHA-256 `c29385bf7803c24b9b4fc9d6db9de0ab428930a74c719fe776207bb5d2be75a6`.

A complete cached-only harness is blocked. `HarnessReadiness.json` records all configured LEAN_PATH directories and the existence check for each required module. In particular, compiled modules for `Mathlib.Combinatorics.SimpleGraph.Triangle.Tripartite`, `Mathlib.Combinatorics.SimpleGraph.Triangle.Removal`, and `Mathlib.Combinatorics.Pigeonhole` are absent. Cached tactic modules alone cannot elaborate the unchanged candidate body. No build, download, compiler, or replacement assumption was used.

The parent target uses the scoped notation `ℝ²`. Its exact source is `FormalConjecturesForMathlib/Geometry/2d.lean:31`, where it denotes `EuclideanSpace ℝ (Fin 2)`. Both the formal-conjectures 2d module and Mathlib's PiL2 module are absent from the configured cache. An eventual narrow harness must preserve that exact type and copy the parent H1 verbatim; replacing it with an unrelated type would not be an exact-target test.

## Potential unused-parameter warning

In the shortened `many_shadows`, `hδ` is no longer explicitly referenced after the binder. The pinned Lean source at `Lean/Linter/UnusedVariables.lean` states that declaration parameters remain checked in tactic proofs even though `linter.unusedVariables.analyzeTactics` defaults to false. It retrieves the instantiated final proof term to determine use. Consequently, a bare `nlinarith` seeing `hδ` in the local context does not prove that the generated certificate retains a reference to it.

This is a concrete warning risk, not an observed compiler diagnostic. Root subsequently authorized renaming only the binder to `_hδ`, preserving the hypothesis and every caller. This precaution follows the inspected linter behavior; it is not based on an observed compiler diagnostic. No compilation has been run.

## Actions

The readiness inspection itself changed no source. The later root-authorized binder precaution is isolated in BinderPrecaution.diff and included in updated counts, hashes, diffs and successful static lint. No incomplete or weakened harness was created, and no compiler process was started.
