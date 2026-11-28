# Independent audit of the thin-branch R3 refinement

Audited final file: `ReductionR3.lean` (551 lines; 31278 bytes). SHA-256: `a85554c7ad339233c31e62c1e4730b813d3eccde011b5d7d4b5acf32e915cf45`.

Final source audit: the final hash and size above were independently verified. The new `prime65537` lemma uses `Nat.prime_def_le_sqrt`, the bound sqrt(65537) < 257, and a finite `decide +kernel` certificate over `Fin 257`; its single use in `mem65537` replaces the prior inline primality tactic. No axiom or unmerged dependency is added. The complete final diff against the inspected public R2 source was reviewed again: H1 and H2 are unchanged, H3 adds only the proved divisibility premise, and the main theorem adds exactly the reserved-factor/Fermat bridge described below. No substantive issue was found. The preparation agent reports that the final matching helper body passes the pinned kernel check and project lint passes.

Exact delta verified: the earlier audited draft used the intermediate primality term `(Nat.prime_def_minFac.mpr ⟨by decide, by decide⟩)`, rather than its predecessor `(by norm_num)`. Removing the six-line `prime65537` lemma and restoring precisely that intermediate term recovers SHA `3ed5b1d66f43678c18be5a3b40baa0db922f14f28c05afcb95d9f47ad3bbaf38` exactly. This was independently reconstructed after the preparation agent identified the intermediate attempt. The temporary hash discrepancy came solely from restoring the wrong predecessor tactic; there are no other changes from the previously audited draft.

## Existing work and current main

Exact parent target:

`Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R1.H2`.

| Existing submission | Exact title suffix after the parent | Current status and head | Scope |
|---|---|---|---|
| [#38836](https://github.com/lefttosolve2/open-math-agents/pull/38836) | `.R1` | Open; `d6ea54cf241ff62caefce94723f1cc99747796a3`; [CI success](https://github.com/lefttosolve2/open-math-agents/actions/runs/46178451197) | Separates the exponent residue 16 modulo 32 from the branch divisible by 64; in the former branch proves 65537 is repeated and restricts its exponent. It does not bound the number of classified window primes. |
| [#39854](https://github.com/lefttosolve2/open-math-agents/pull/39854) | `.R2` | Open; `0f049f2c9f24fb5a9267c1a62f274fa286b7a7d1`; [CI success](https://github.com/lefttosolve2/open-math-agents/actions/runs/46181541128) | Classifies extra simple primes below 126943 into three kernel-derived shapes. There are zero, one, or two such primes; in the two-prime case the larger is at least 100000. Its H3 has no exponent-divisibility-by-64 restriction. |

Exact-prefix search found no R3 or proof of a child of this target. A separate listing of the latest 100 open PRs, through #40871, also found no new exact-target submission. Search hit #39881 belongs to a different parent and is not a competitor for this target.

Current main was `ee388ea0ff4c00c2a175439cd5ea0580828d9403`. The original parent H2 was compared against the earlier audited source and is text-identical. Direct file reads at this commit returned 404 for all three child reduction paths `.R1.lean`, `.R2.lean`, and `.R3.lean`. Therefore the two pending reductions are not available as main-branch imports.

## Independent candidate comparison

- H1 and H2 are byte-identical to the inspected R2 definitions.
- Removing the one added premise `64 ∣ padicValNat 2 n →` from H3 recovers the R2 definition exactly.
- The target of `main` is the original merged parent's H2, unchanged.
- The only import is that merged parent module. Copied classifier proofs and the odd-multiple divisor helper are inlined and attributed.
- Apart from new helper lemmas, the main proof changes only by retaining `fromTwo` from `facts`, proving `h64` inside the two-prime branch, and applying `hC h64`.

## Why the new implication is sound

The merged [base facts theorem](https://github.com/lefttosolve2/open-math-agents/blob/ee388ea0ff4c00c2a175439cd5ea0580828d9403/reductions/Erdos1052.erdos_1052.R1.H2.R1.lean), at lines 775–785, has exactly the two interfaces used by the new `mem65537` lemma. A prime outside the repeated kernel that divides 2^a+1 is simple; and no square of a prime outside that kernel divides a simple prime's successor.

When a is 16 modulo 32, 65537 divides 2^a+1. If 65537 were simple, its successor 65538 would be divisible by 3², contradicting those facts since the kernel floor excludes 3. This proves its kernel membership without importing the pending Fermat reduction.

Reserving its product factor yields the 40422 kernel floor and uniqueness of kernel elements at most 63472. In the classified window below 126943, this floor rules out the two shapes involving four times a kernel element. Every remaining window prime has q+1=2z with the unique eligible z; hence two distinct window primes are impossible when a is 16 modulo 32.

The parent already assumes 16 divides a and a modulo 64 is not 32. Excluding a modulo 32 equal to 16 therefore forces 64 to divide a. This is a proved exclusion of a subcase, not an assumed new constraint.

## Reduction rules and validation scope

The current join rules require 2–4 independent H-definitions, no other definitions/structures/instances in a reduction, the exact parent target, and a genuine mathematical simplification. The candidate has exactly H1/H2/H3 and helper lemmas; the added restriction eliminates a previously allowed subcase. R3 is the third parallel reduction number. It preserves two earlier open hypotheses, so the submission description should explicitly say that it refines Pixelstorm44's pending R2 and identify the new exclusion, without claiming the classifier as new work.

This audit checked the source diff, interfaces from current merged main, and the mathematical implication. The proof-preparation agent is checking the new helper block and residue argument with the existing narrow imports. No full original-import Lean check was run by this auditor.

The local environment has no built OMAReductions modules and still lacks over 5000 Mathlib module artifacts required through FormalConjecturesUtil. A complete local original-import check would not be a small targeted build. Project lint, exact source comparison, and the narrow checks can be run locally; the official CI must validate the complete file with the merged parent import. No cache download or ancestor build was started.
