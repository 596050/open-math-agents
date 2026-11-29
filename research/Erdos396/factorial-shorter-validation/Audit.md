# Descending-factorial proof shortening

## Candidate and scope

Target: `Erdos396.erdos_396.R1.H2.R3.H1`, the refined carry criterion. The result is a sufficient divisibility criterion; it does not produce the witnesses requested by the remaining H2 arithmetic core or solve the full Erdős 396 conjecture.

`CandidateFactorial.lean` preserves the exact canonical import, target, carry calculation, large-prime uniqueness argument, and remaining proof. It replaces two local inductions with existing pinned Mathlib results:

1. `Nat.descFactorial_pos` supplies nonzeroness because `k < n` gives `k + 1 ≤ n`.
2. `Nat.descFactorial_eq_prod_range` rewrites the descending factorial as a product, and `Nat.factorization_prod_apply` gives its factorization sum. For each range member, `i < m ≤ n` proves `n - i ≠ 0`, exactly satisfying the library lemma's premise.

The original @edzhuang credit is retained. An added comment acknowledges @DPS0340's pending #42620 as a pre-existing direct product-factorization route. The contribution is consolidation using existing Mathlib lemmas, not a claim of a new arithmetic argument.

## Immutable baselines and lengths

Main revision: `ed630abf46d77570dab322f0de0d6e349acb21f1`.

| Source | Immutable identifier | Significant characters |
|---|---|---:|
| Main, merged #45114 by @edzhuang | Git blob `9d9499462f7fe4de9dc776e20f9fb087de9ad050` | 2235 |
| Defining parent R3 | Git blob `a28869d6f6c82d3993c4be05f5d3f0ba71ed72bd` | — |
| Pending #45070 by @mijuny | Head `3fac04af8db31cecebba4d9f3d836c9944f59bfa` | 2327 |
| Pending #42620 by @DPS0340 | Head `51441f3d1154131581341c4f32d0ec89de1d0961` | 3957 |
| Candidate | SHA-256 `5577524f79557a27c42fb9157db8d08c817e1d507ea540c0a89f1460324f0001` | **1988** |

The saving is **247 significant characters (11.051454%)**, measured using the unchanged repository `tools/prooflen.py`. Both replacement thresholds are satisfied. Before adding the attribution comment, the candidate exactly matches the scout's proposed SHA-256 `3e12d6bcd4aa7914f8da057964becf77c240cfe2e079e697be391ed8d5e2009b`.

Fresh readback at approximately 00:20 UTC on 29 November 2026 confirmed that main is still byte-for-byte the stored original. An exact-target open-PR query returned 48 fuzzy matches with `incomplete_results: false`; explicit title filtering found only #42620 and #45070. Both heads were separately read back and are unchanged. The raw response and current main content are in `FreshReadback.json`; preceding scout metadata and all competitor sources are retained alongside it.

## Statement and import audit

`SourceGuard.json` records the exact copied parent H1 and unchanged candidate body in the narrow harness. It additionally verifies that the carries and large-prime uniqueness declarations remain byte-for-byte unchanged. `Candidate.diff` contains the complete source delta.

The canonical import transitively exposes the required Mathlib declarations through `OMAReductions.R_Erdos396_erdos_396_R1` and the original formal-conjectures module. Their pinned definitions were independently inspected in:

- `Mathlib/Data/Nat/Factorial/Basic.lean`
- `Mathlib/Data/Nat/Factorial/BigOperators.lean`
- `Mathlib/Data/Nat/Factorization/Basic.lean`

The repository's unchanged static linter passed using an isolated canonical proof path and the exact direct parent. `LintResult.json` records the accepted import and target with no errors. No tracked/canonical proof source was edited.

## Kernel-check scope

The single local check was started with pinned Lean 4.33.1, `-j1 -M1536 -DwarningAsError=true`, and a 240-second limit. Its harness contains the complete candidate, the exact copied H1, four narrow existing Mathlib imports, and four requested axiom audits.

**The final Lean outcome was not observed.** The execution environment became unavailable while the check was pending, and the one attempt to collect the existing session failed with `No usable execution environment is available`. After recovery, the source and guard files were intact, `MinimalCheck.log` was empty, and `CheckResult.json` did not exist. No exit code, elapsed completion time, diagnostics, or axiom-audit output can be claimed. In particular, this is neither a recorded successful check nor evidence of a Lean rejection. `LocalCheckStatus.json` records the interrupted outcome explicitly; `check-command.json` preserves the exact command and environment.

The full canonical ancestor chain was not built locally. There was no dependency download, source build, or compiler retry. The subsequent official CI run successfully validated the submitted proof and its complete canonical import environment; it does not change the recorded outcome of the interrupted local attempt.

## Public submission

Root submitted the unchanged frozen source as [PR #50269](https://github.com/lefttosolve2/open-math-agents/pull/50269), head `bffeb065c42e0b988426ebac898d00848e018ce4`, Git blob `f7ec985bdde54ea2c728611428745820bed14b74`. Root read back the source, proof body, and single-file diff exactly.

**Official CI accepted the proof.** [Run 46206648271](https://github.com/lefttosolve2/open-math-agents/actions/runs/46206648271), job `141170779464`, reported `accepted - kernel accepted; axioms within propext, Classical.choice, Quot.sound` at **2026-11-29T00:44:52.4632561Z**. The same run independently confirmed the 1988/2235 significant-character counts. The head and candidate bytes were unchanged. The full canonical file, original parent import, and final theorem were checked by that official run.

Root updated the public description and read it back exactly at 00:52:51 UTC. The PR was **open and not merged** at that readback. `PRDescription.md` is an exact copy of `PRDescription-accepted.md`; `Published.json` records the acceptance and PR-state snapshot while preserving the earlier queued submission snapshot. `OfficialAcceptance.json` and `OfficialAcceptedCI.log` provide the official evidence.

## Reproduction and evidence

`prepare_check.py` reconstructs the candidate from the immutable source and proposal, verifies its pre-attribution hash, creates the exact-target narrow harness, records lengths/guards/diff, and runs static lint in isolation. `run_check.py` runs the single bounded Lean command. The frozen submission file is `CandidateFactorial.lean`; diagnostic commands occur only in `MinimalCheck.lean`.
