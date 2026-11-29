# Exact-body check readiness

The existing cache lacks the exact geometry dependencies needed to elaborate the unchanged target and geometric witness:

- `Mathlib.LinearAlgebra.AffineSpace.AffineSubspace.Basic`
- `Mathlib.Analysis.InnerProductSpace.PiL2`
- `FormalConjecturesForMathlib.Geometry.2d`

`Mathlib.Data.Finset.Card` and `Mathlib.Data.Finset.Prod` are cached. Their public cardinality declarations match the new proof by source inspection, but this alone does not provide the exact Euclidean target. No compiler, build, download, or weakened replacement harness was run. Full canonical validation and axiom checking remain for official CI.

`HarnessReadiness.json` records the checked paths and timestamp.
