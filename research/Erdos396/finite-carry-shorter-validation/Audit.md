# Refined finite carry certificate: bounded shortening scout

## Concrete candidate

Target: `Erdos396.erdos_396.R1.H2.R3.H2.R1.H1`, the refined carry comparisons for `5 ≤ k ≤ 16`.

`CandidateFiniteCarry.lean` has **2,843 significant characters**, measured with the unchanged repository `tools/prooflen.py`. The merged proof has **76,289**; the sole exact pending competitor has **31,743**. The candidate saves **73,446 (96.273381%)** against main and **28,900 (91.043695%)** against that competitor.

Frozen candidate SHA-256: `49b3fe2ab7d30100f983f20b0fd22e10f41f636606cda917a03d8a2bc50a0531`.
Git blob: `5870a744e0450c746b6a68c7e7520cb634fba12b`. UTF-8 bytes: 4,025.

This submitted shortening has been accepted by official CI. It is not a newly discovered witness or a proof of the open range `k ≥ 17`; the PR remains open rather than merged.

## Source and prior-work audit

The initial immutable main snapshot was `4fa7816f2c4585410cc5075d288baa87827069e1`. Root subsequently confirmed the same proof and parent blobs at fresh publication base `460b6c7f87fa16078a6b43db10c5643c6e823a5d` (tree `4fb6ee87501d89fb4d82acfbf2a831c40e28cce5`).

| Source | Immutable provenance | Significant length |
|---|---|---:|
| Main proof, by @Salofe, merged #45321 | Blob `8474a07a1ddbd7fbce6c5a47fe233e7b58041afe` | 76,289 |
| Exact defining parent | Blob `cfdac007c81e87abd59ba626b6f745321be2d854` | — |
| Exact pending #49269, by @mijuny | Head `545f55fde171280ea5a610e392056bcb924d46d2`; blob `e794771305b5d131f6cde110603f95b420ae25b1` | 31,743 |
| Reused compact certificate, credited to @Genbox, merged #39134 | Head `1844875b5e50eec09138ae1260f1566c8f209a4c`; merge `737ccc0cde12bd3ead955a44447a611b3be751ae` | Only its helper block is reused |

The target's fresh GitHub query was `repo:lefttosolve2/open-math-agents is:pr is:open "Erdos396.erdos_396.R1.H2.R3.H2.R1.H1" in:title`, with `per_page=100`. It returned 22 items, `incomplete_results: false`; all titles were inspected, with #49269 the only exact match. Neighboring IDs were excluded explicitly. Raw search and pinned PR metadata are saved in `PendingSearch396.json` and `PriorAudit.json`.

The candidate preserves the two original imports, including the mandatory first import. It does not import a sibling proof or the target proof itself. Instead, it copies the complete private certificate block from published #39134: witness, factor table, carry count, finite primality and carry checks, coprimality, product identity, and `witnessDivides`. That block is **byte-for-byte unchanged**. Original @Salofe attribution and the @Genbox certificate credit are explicit. The numerical witness remains Justin Dehorty's `20021368432952099`.

## Mathematical substitution

The existing compact certificate proves

`witness.descFactorial 17 ∣ witness.centralBinom`.

The new helper applies `Nat.factorization_le_factorization_of_dvd_right` to this divisibility. Both inputs are nonzero: the descending factorial has length 17 below the witness, and the central binomial coefficient is positive. `Nat.descFactorial_eq_prod_range` and `Nat.factorization_prod_apply` identify the left valuation with the sum of valuations of the 17 consecutive factors. Each factor is nonzero because its index is below 17.

On the right, `Nat.factorization_choose'` expresses the central binomial valuation as the target carry count. `Nat.log_le_self` supplies the required upper bound `2 * witness + 1`. The prime-factorization/valuation identity and `two_mul` normalize the result. The total sum over `range (k+1)` is bounded by the full sum because `k ≤ 16`; every individual term is also bounded by that sum. These give both clauses of the exact parent H1, including primes above k, without a separate 74-way case split.

`SourceGuard.json` verifies the unchanged witness, all 74 ordered prime/exponent pairs, and equality of their product with the original main proof's giant product. These static checks do not replace kernel validation of the numerical certificate; that certificate is copied from the already accepted #39134 proof. Root confirmed its accepted official run `46187851562`.

## Import and elaboration risk

All newly used declarations are public Mathlib lemmas available through the existing `import Mathlib`. `MathlibSignatures.json` records eight relevant declarations, exact source excerpts, file hashes, and agreement with pinned Mathlib commit `0df444a360eaa60ab8c11dca51a86af692955474`.

The principal new elaboration points are the factorization rewrite over a finite product and normalization of the two equivalent carry predicates. The conditional harness isolates these points; no additional theorem is assumed beyond an explicit divisibility premise. No upstream conjecture proof, `sorry`, new axiom, unsafe declaration, or native decision procedure is used.

## Static validation and conditional harness

The unchanged repository linter passed in an isolated canonical proof path with the exact defining parent. `LintResult.json` records exit 0, the correct target/import, and no errors. No canonical workspace proof was modified.

`ConditionalBridgeCheck.lean` contains the exact parent H1, the exact witness definition, and the new bridge and final proof bodies. Its only proof transformations are adding an explicit `witnessDivides` hypothesis to the helper and conditional solution, renaming the latter, and passing the hypothesis at the two helper calls. The preparation script reverses those transformations and checks byte equality. It imports only four narrow Mathlib modules and requests axiom reports for the two theorems.

Harness SHA-256: `13bc9fade4cf2fcb82676d183e4ae6f0455124737ed18525b15bced96e022e43`.

**The conditional bridge check passed.** Root ran the unchanged harness with pinned Lean 4.33.1, `-j1 -M2048 -DwarningAsError=true`, and a hard 240-second limit. It returned exit 0 in **2.123 seconds**, finishing at 00:43:43 UTC on 29 November 2026. Both `full_carries` and `OMA.conditional_solution` report only `propext`, `Classical.choice`, and `Quot.sound`. The exact command, environment, result, and axiom output are preserved in `BridgeCheck2-command.json`, `BridgeCheck2-result.json`, and `BridgeCheck2.log`.

The earlier run at `-M1536` returned exit -6 after 5.331 seconds with an explicit `lean::memory_exception` at the configured memory cap; it produced no proof verdict. `BridgeCheck-command.json`, `BridgeCheck-result.json`, and `BridgeCheck.log` preserve that attempt. Only the memory cap changed for the successful run; the harness SHA remained `13bc9fade4cf2fcb82676d183e4ae6f0455124737ed18525b15bced96e022e43`.

This local check validates the new bridge with the divisibility certificate as an explicit hypothesis. It does **not** locally recheck the copied numerical certificate or the full canonical import chain. The subsequent successful official run checked the complete canonical submission, including that certificate and the final theorem. The copied certificate separately has the already accepted #39134 provenance described above. This scout agent ran no compiler, build, or dependency download; root owns the two recorded local checks. `prepare_audit.py` reproduces the source guards, lengths, harness, diff, and static lint while preserving recorded validation metadata.

The independent reviewer found no mathematical or interface gap by source inspection, independently compared the complete copied certificate block, and confirmed the implicit `(a := p)` parameter of the valuation monotonicity theorem. This static review is distinct from the subsequent conditional kernel check; its separate report is `IndependentReview.md`.

## Official acceptance and public status

[PR #50894](https://github.com/lefttosolve2/open-math-agents/pull/50894) retains head `660d5db495c0798a750d5e22ac964efaf9919e8c`. [Run 46208142625](https://github.com/lefttosolve2/open-math-agents/actions/runs/46208142625), job `141175474859`, reported **accepted** at **2026-11-29T00:59:44.3812826Z**: kernel acceptance with axioms within `propext`, `Classical.choice`, and `Quot.sound`. It confirmed 2843 versus 76289 significant characters.

Root updated the public description at **2026-11-29T01:16:19Z** and verified the exact API readback; the unchanged head remained **open and not merged**. `Published.json`, `OfficialAcceptance.json`, and `OfficialAcceptedCI.log` preserve this status and evidence. `PRDescription.md` and `PRDescription-accepted.md` now contain that confirmed public body. `PRDescription-published.md` preserves the original submission description, and every local validation record remains unchanged.

## Other bounded source inspections

Fresh merged #46198 (`Erdos101.erdos_101.R2.H2.R1.H1`) has 3,331 significant characters and already consolidates its double-anchoring argument. No separate shortening was proposed. Its pending query had 232 fuzzy matches; only the first page was fetched, so this packet makes no complete pending-search claim for that discarded target.

Fresh merged #46256 (`Erdos142.erdos_142.variants.lower.R1.H2.R3.H1.R1.H1.R3.H2`) has 2,784 significant characters. Its five exact pending sources measure 2,941 (#44011), 3,253 (#43296), 6,393 (#40778), 7,731 (#41749), and 8,725 (#39585). No concrete further theorem substitution was pursued after identifying the finite-certificate candidate.

No desk lease or public mutation was made. Root owns further validation and publication.
