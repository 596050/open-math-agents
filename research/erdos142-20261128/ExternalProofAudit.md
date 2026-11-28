# Pinned Progressions theorem source audit

Date: 2026-11-28. This is a source and public metadata audit. It is **not** a successful compilation, a kernel recheck, or a proof of the original H2 target.

## Finding

At `openai/math` commit `adc7f1241b42e322a6451854ab7e4b4c146bf78a`, the claimed quantitative theorem has a substantial, completely present Lean source dependency graph. No source hole, custom axiom, unsafe proof construction, module cycle, or semantic mismatch in the endpoint definitions was found. Its actual verification status cannot be decided from this audit alone. The remaining concrete task is an isolated build and axiom/kernel audit using the exact Lean 4.34.1 and Mathlib pin below.

The previous inference from the scope of result 159 needs correction: the reciprocal theorem selected by its comparator is a projection of the **same joint theorem** whose first projection is the quantitative theorem. The documentation's exclusion of the quantitative bound from the comparator statement does not establish that the quantitative proof was excluded from verification. A genuine source build and trusted check of that joint declaration would cover both proof components.

## Exact declarations and semantics

Sources, pinned to the audited commit:

- [Model.lean](https://github.com/openai/math/blob/adc7f1241b42e322a6451854ab7e4b4c146bf78a/lean/OAI/Combinatorics/Progressions/Model.lean)
- [Results/Conclusions.lean](https://github.com/openai/math/blob/adc7f1241b42e322a6451854ab7e4b4c146bf78a/lean/OAI/Combinatorics/Progressions/Results/Conclusions.lean)
- [ComparatorChallenges/ErdosReciprocal.json](https://github.com/openai/math/blob/adc7f1241b42e322a6451854ab7e4b4c146bf78a/lean/ComparatorChallenges/ErdosReciprocal.json)

`Model.lean` imports only Mathlib and declares the following inside `OAI.Erdos3`:

```lean
def HasAP (A : Set ℕ) (k : ℕ) : Prop :=
  ∃ a d : ℕ, 0 < d ∧ ∀ i < k, a + i * d ∈ A

def APFree (A : Set ℕ) (k : ℕ) : Prop := ¬ HasAP A k

noncomputable def extremalNumber (k N : ℕ) : ℕ := by
  classical
  exact (((Finset.Icc 1 N).powerset).filter fun S : Finset ℕ ↦ APFree (S : Set ℕ) k).sup
    Finset.card

def QuantitativeDensityBound (k : ℕ) : Prop :=
  ∃ C c η : ℝ, 0 < C ∧ 0 < c ∧ 0 < η ∧
    ∀ N : ℕ, 3 ≤ N →
      (extremalNumber k N : ℝ) ≤
        C * N * Real.exp (-c * (Real.log (Real.log N)) ^ (1 + η))

def QuantitativeDensityTheorem : Prop :=
  ∀ k : ℕ, 3 ≤ k → QuantitativeDensityBound k
```

Thus the source statement uses `log (log N)`, not the stronger bound involving `log N` described elsewhere in the manuscript catalogue. The displayed bound itself suffices for H2 with epsilon 1, given the separately checked extremal-function bridge and analytic implication. The source endpoint definitions occur once, and `Conclusions.lean` has no section hypotheses or implicit external assumptions surrounding its final theorem.

`Conclusions.lean` declares:

```lean
theorem manuscript_main_theorems :
    QuantitativeDensityTheorem ∧ ReciprocalProgressionTheorem := by
  apply manuscript_targets_of_uniform_relative_lifting
  intro k hk
  refine ⟨VectorPolynomial.scalarNativeDimension (k - 2),
    VectorPolynomial.scalarNativeDimension_pos (k - 2), ?_⟩
  intro discount hdiscount hhalf
  exact exists_manuscriptRelativePatchPower (k - 2) (by omega) discount hdiscount hhalf

theorem manuscriptQuantitativeDensityTheorem : QuantitativeDensityTheorem :=
  manuscript_main_theorems.1

theorem manuscriptReciprocalProgressionTheorem : ReciprocalProgressionTheorem :=
  manuscript_main_theorems.2
```

The comparator config selects `OAI.Erdos3.manuscriptReciprocalProgressionTheorem` from `OAI.Combinatorics.Progressions.Main`. That module imports `Results.FullLibrary`, which imports `Results.Conclusions`. The config permits only `propext`, `Quot.sound`, and `Classical.choice`. Its `enable_nanoda` setting is false. The `sorry` in the separate challenge statement is an intentional placeholder and is not an import dependency of the solution theorem.

## Dependency audit

The source checkout was detached at the exact commit above. Only Progressions sources were materialized. They were inspected as data; no external project code, Lake configuration, compiler, or proof build was executed during this audit.

| Measure | `Results.Conclusions` transitive OAI closure |
| --- | ---: |
| Local Lean modules, including the endpoint | 4,136 |
| Source bytes | 52,171,954 |
| Source lines | 1,021,060 |
| Import occurrences | 8,083 |
| Maximum module dependency depth | 448 |
| Missing local imports | 0 |
| Module import cycles | 0 |

All external imports are Mathlib modules. No other package in the repository's much larger dependency list is imported by this theorem's closure. `Mathlib` itself is imported by 64 modules and `Mathlib.Tactic` by 137; a narrow OAI endpoint build still needs the broad Mathlib import graph. The comparator's `Progressions.Main` has a larger closure of all 4,774 Progressions modules.

Both a raw token scan and a scan masking nested Lean comments and quoted strings found no occurrence in the 4,136-module closure of:

```text
sorry admit axiom unsafe implemented_by native_decide sorryAx addDecl
ofReduceBool trustCompiler skipKernelTC opaque extern elab macro syntax
initialize run_cmd run_tac partial builtin_initialize local_elab set_option
```

These scans are useful negative evidence, not a substitute for elaboration and kernel checking. They do not certify that tactic scripts succeed or that imported Mathlib artifacts have been independently checked. No local proof failure or mathematical counterexample was discovered.

### Reproducing the source audit

The accompanying [audit_progressions.py](audit_progressions.py) uses Python's standard library and reads a clean checkout of the pinned repository. It does not execute any project configuration, install dependencies, or compile Lean. After obtaining that checkout, run:

```bash
python3 audit_progressions.py /path/to/openai-math --manifest source-sha256.txt
```

The script checks the commit and absence of tracked source edits, follows the imports, detects missing modules and cycles, masks nested comments and strings for the token scan, and prints the counts and source-manifest hash. Its independently reproduced counts match the initial audit exactly.

SHA-256 of the resulting source manifest:

```text
4096937c4d09e57685dda3c6ce6969f527436362e602c1ea35cc0757409a92a2
```

## Compiler requirements and realistic audit boundary

| Component | Exact source requirement |
| --- | --- |
| Lean toolchain | `leanprover/lean4:v4.34.1` |
| Mathlib repository | `https://github.com/leanprover-community/mathlib4.git` |
| Mathlib commit | `d13f23b723b8a846827a245b89c10fc7d3f11612` |
| Package Lean option | `autoImplicit := false` |
| Quantitative endpoint | `OAI.Combinatorics.Progressions.Results.Conclusions` |

The original Lake file contains automatic patching and initialization for unrelated dependencies. The inspected patch list contains no Mathlib patch. A minimal isolated audit project can use the unchanged Progressions sources, the same `autoImplicit` option, and only exact-pin Mathlib with its own dependencies. This avoids initializing the unrelated manuscript packages. It would be an alternative build harness, not a claim to have run the original repository's full build.

The currently installed task environment is Lean 4.33.1 with a different Mathlib pin. Its already checked conditional H2 bridge cannot certify these external 4.34.1 proof files. No 4.34.1 compiler or Mathlib download was attempted during this audit. No compiler-time or memory requirement for the million-line dependency graph has been measured.

The useful next verification would compile the unchanged endpoint at these exact pins, typecheck its application against an explicit restatement of the bound above, and inspect `#print axioms` for `manuscript_main_theorems`, `manuscriptQuantitativeDensityTheorem`, and `manuscriptReciprocalProgressionTheorem`. An independent exported-kernel/comparator audit would strengthen the result beyond a source build. Merely importing unchecked prebuilt OAI artifacts or reading a comparator config would not establish this.

## Public pass metadata search

The following GitHub API observations were made on 2026-11-28 for the exact commit:

- Commit combined status: zero individual statuses. The API's aggregate state is `pending`, which here does **not** identify a running or failed check.
- Commit check runs: zero.
- Actions workflow runs filtered to this commit: zero.
- Repository releases: empty.
- The repository tree contains no GitHub workflow or Lean verification-log files.

The formalization catalogue has `review.status: unchecked`; this is catalogue review metadata and is not an observed compiler failure. [Result 159 documentation](https://github.com/openai/math/blob/adc7f1241b42e322a6451854ab7e4b4c146bf78a/lean/docs/159.md) says the reciprocal-sum statement is formalized and describes the comparator's statement scope. The repository contains the comparator configuration and instructions, but this audit located no recorded trusted pass for it. No inference of invalidity follows from missing public pass metadata.

## Status for the Left to Solve work

The evidence now supports a considerably stronger statement than a documentation-gap note: an exact, semantically relevant, source-complete candidate proof exists, with no detected holes or nonstandard proof construction in its dependency closure. It remains uncompiled and independently unaudited **by this session**. The appropriate status remains conditional unless a trusted check of these pinned declarations is obtained. This audit neither establishes H2 as solved elsewhere nor refutes it.

## Storage feasibility of the independent build

A subsequent read-only assessment found about 1.02 GiB free on the workspace filesystem and 1.90 GiB free on a separate temporary filesystem. The existing Lean 4.33.1 toolchain occupies about 2.9 GiB; its pinned Mathlib build has about 6.1 GiB of logical compiled outputs. Those outputs cannot certify the different Lean/Mathlib pins required here. Reproducible compressed downloads could reclaim about 429 MiB of allocated storage, which is insufficient to host the second environment alongside the working one.

The [official Lean 4.34.1 release metadata](https://api.github.com/repos/leanprover/lean4/releases/tags/v4.34.1) lists the x86-64 Linux `.tar.zst` at 580,432,872 bytes compressed. The endpoint closure imports the full `Mathlib` module from 64 files and `Mathlib.Tactic` from 137 files, so selecting only the quantitative endpoint still requires the broad Mathlib dependency graph. No 4.34.1 release asset was downloaded, no toolchain was installed, and no external proof build was attempted in this assessment.

A larger executor can use an isolated Lake package with `autoImplicit := false`, the exact required Mathlib commit, and the unchanged OAI source closure. The targeted build is `OAI.Combinatorics.Progressions.Results.Conclusions:olean`; afterward check an explicit restatement of the quantitative theorem and print axioms for the joint theorem and both projections. This avoids executing the original project’s unrelated dependency-patching configuration. It is an alternative pinned harness, not a claim to have run the original whole-project build.

An initial planning budget of 12–15 GiB of additional free disk would accommodate a comparable compiler/Mathlib environment plus some output headroom; the OAI build’s actual output size, runtime, and peak memory remain unmeasured. The storage limitation is independent of the mathematical validity of the theorem.
