# Erdős 1052: checked research helpers

This directory contains checked Lean helpers for the unitary-perfect-number reductions. All pass Lean 4.33.1 with warnings treated as errors and depend only on subsets of `propext`, `Classical.choice`, and `Quot.sound`. Each keeps the assumptions needed for its application explicit.

| Helper | Checked source | Documentation | Scope |
| --- | --- | --- | --- |
| Mandatory smooth-element correction | [MandatorySmoothCorrection.lean](MandatorySmoothCorrection.lean) | The sections below | Eight lemmas: a finite-sum correction and an exact rational certificate for the reported `65537` subcase |
| Coprime core and seed split | [CoreSeedSplit.lean](CoreSeedSplit.lean) | [CoreSeedSplit.md](CoreSeedSplit.md) | Nine declarations: a conditional unitary gcd split, an explicit positive-exponent balance adapter, and an exact squarefree-seed example |
| Seed source rigidity | [SeedSourceRigidity.lean](SeedSourceRigidity.lean) | [FivePrimeRefinements.md](FivePrimeRefinements.md) | Two endpoints: an absent source forces the exceptional prime to divide the seed, then forces core 17 and exponent 4 modulo 8 |
| Exceptional core from the balance | [SeedSourceBalance.lean](SeedSourceBalance.lean) | [FivePrimeRefinements.md](FivePrimeRefinements.md) | One endpoint: the exact balance and a bad odd core-shift divisor force core 17, a core exponent divisible by 4, and a two-adic exponent 4 modulo 8 |
| Core-shift residue classification | [CoreShiftResidues.lean](CoreShiftResidues.lean) | [FivePrimeRefinements.md](FivePrimeRefinements.md) | Two endpoints: every odd core-shift prime is 1 modulo 3 throughout the positive balanced five-core family, eliminating the exceptional branch |
| Parity-refined leaf estimate | [ParityLeafBound.lean](ParityLeafBound.lean) | [FivePrimeRefinements.md](FivePrimeRefinements.md) | Four endpoints: odd powers of two and a uniform finite product bound for prime leaves over cores 1 modulo 3 |
| Complete core-corrected leaf certificate | [SevenLeafCorrection.lean](SevenLeafCorrection.lean) | [FivePrimeRefinements.md](FivePrimeRefinements.md) | Four endpoints: splitting the first exponent fiber proves the exact finite-mass H1 in PR #41705 for cores 7 and 31 |
| Modulus 1995 integer certificate | [WheelLeaf1995.lean](WheelLeaf1995.lean) | [ThickKernelRefinement.md](ThickKernelRefinement.md) | Eight endpoints: bounded alpha table, small-power transitions, integer ceiling bounds, and exact aggregate coefficients at cutoffs 2100 and 25000 |
| Generic rational fiber bridge | [WheelFiberBridge.lean](WheelFiberBridge.lean) | [ThickKernelRefinement.md](ThickKernelRefinement.md) | Integer coefficient conversion, ceiling aggregation, fourteen-factor fiber bound, geometric tail, and minimum-preserving edge inequality |
| Concrete modulus 1995 fiber bounds | [WheelFiber1995.lean](WheelFiber1995.lean) | [ThickKernelRefinement.md](ThickKernelRefinement.md) | Checked finite-product bounds with coefficients 1.251259 and 1.250691; positive exponent, successor residue, and leaf-weight premises are explicit |
| Rational edge contractions | [WheelEdge1995.lean](WheelEdge1995.lean) | [ThickKernelRefinement.md](ThickKernelRefinement.md) | Eight endpoints: generic integer-to-rational edge bound, explicit invalid-state fallback, envelope bounds, large multipliers, and five small powers of two |
| Full smooth-mass budget | [SmoothKernelBudget.lean](SmoothKernelBudget.lean) | [ThickKernelRefinement.md](ThickKernelRefinement.md) | The admissibility product bounds the full Euler-product excess by 4/[2097(card+3)], together with a core-product scaling estimate |
| Conditional thick-kernel thresholds | [ThickKernelThresholds.lean](ThickKernelThresholds.lean) | [ThickKernelRefinement.md](ThickKernelRefinement.md) | Exact rational comparisons give cardinality limits 17 and 4 only under an explicit new master-inequality hypothesis |
| Six remaining large suppliers in the sole-5 branch | [FiveSupplierPruning.lean](FiveSupplierPruning.lean) | [FiveSupplierPruning.md](FiveSupplierPruning.md) | Explicit closure, residue, square, and valuation-budget premises reduce PR #44346.H4's sixteen candidates to six |
| Five reserved Fermat successors | [FermatSuccessorCounting.lean](FermatSuccessorCounting.lean) | [FermatSuccessorCounting.md](FermatSuccessorCounting.md) | Explicit kernel and seed-forcing premises give card S ≤ 119 and v_r(m) ≤ 113 for every residue-two prime dividing 2^m+1; the UPN adapter remains separate |
| Exact five-adic budget and relative seed support | [SeedFiveBudget.lean](SeedFiveBudget.lean) | [SeedFiveBudget.md](SeedFiveBudget.md) | Exact valuation identity for the literal fixed-core equation; five-free cores have no remaining five-adic costs, and relative seed support of size at most two gives a conditional pair bound of five |
| Growth of fresh seed primes | [FermatSeedGrowth.lean](FermatSeedGrowth.lean) | [FermatSeedGrowth.md](FermatSeedGrowth.md) | A fresh marked seed prime is larger than its layer prime; seven-slot support excludes every marked seed prime from the exponent, with a checked literal-balance adapter for 65537 |

Several helpers prove complete finite-product propositions; others provide structural or conditional arithmetic results. None proves the full five-prime or thick-kernel uniform exponent bound, or resolves Erdős 1052. The documentation distinguishes checked implications from the unfinished unitary-perfect-number integrations, and credits the existing reductions and team estimates they use. These are research publications, not official accepted submissions by this fork.

## Mandatory smooth-element correction

The following sections document the finite mandatory-element correction and its rational certificate in [MandatorySmoothCorrection.lean](MandatorySmoothCorrection.lean).

**Status:** all eight public lemmas pass Lean 4.33.1 with warnings treated as errors and use only `propext`, `Classical.choice`, and `Quot.sound`. The full number-theoretic wrapper has not been compiled here. This is a research helper, not a proof of the assigned H2, an accepted desk submission, or a resolution of Erdős 1052.

## Motivation and attribution

Let `a = padicValNat 2 n` and let `S` be the odd prime factors whose squares divide a unitary perfect number `n`. Left to Solve note **189715**, by **@CataP97**, reports a checked deduction that `65537 ∈ S` when `a ≡ 16 (mod 32)` under the current H2 hypotheses. The author's source was requested in note 190444; that membership proof has not been independently replayed here.

The new contribution is the finite mandatory-element correction and its concrete smooth-weight corollary. It exploits that reported membership to improve the existing smooth-sum estimate. The beta weights, parent bounds, and master inequality come from the existing `Erdos1052C18` reduction. The code keeps the membership assumption explicit, so the checked result is independent of the status of the reported number-theoretic lemma.

The step studied in this section is:

```text
Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H2.R1.H2.R1.H2
```

It asks for a uniform bound on `a` under its displayed hypotheses. Eliminating the `a ≡ 16 (mod 32)` subcase would leave the separate **`64 ∣ a`** branch, which this helper does not bound.

## The finite insertion lemma

Fix an admissibility predicate and rational weights `f` and `g`. Suppose every finite admissible set `T` satisfies

$$
\sum_{u\in T} f(u)\le B,
$$

and `0 ≤ g(u) ≤ f(u)` on admissible elements. If a particular `q` is admissible, then every finite admissible `U` satisfies

$$
\sum_{u\in U}g(u)\le B-f(q)+g(q).
$$

The proof applies the original budget to `insert q U`, compares the sums after erasing `q`, and uses nonnegativity to dominate the original `g`-sum. It works whether `q` was already present or absent. The budget must hold for every finite admissible set with the **same** predicate, functions, and constant.

For the intended application, keep the prime set **`N = S` fixed** and insert `65537` only into the auxiliary set of smooth integers `U`. Enlarging `N` would change other hypotheses involving its cardinality and products; the checked insertion argument does not do that.

## Concrete weights and exact certificate

The master inequality uses

| Condition on `u` | `g(u)` |
| --- | --- |
| `u % 3 = 1` | `4 / (3u - 4)` |
| Otherwise | `2 / (3u - 2)` |

For `u ≥ 25000`, the file proves

$$
0\le g(u)\le\frac A u,
\qquad A=\frac43\frac{75000}{74996}=\frac{25000}{18749}.
$$

Given a universal finite reciprocal budget of `1/24999`, the uncorrected bound is `D₀ = A/24999`. Since `65537 ≡ 2 (mod 3)`, its actual weight is smaller than that envelope. Inserting it gives the checked bound

$$
\begin{aligned}
D_{65537}
&=\frac A{24999}-\frac A{65537}+\frac2{3\cdot65537-2}\\
&=\frac{260688594193574}{6039356927427470283}
\approx0.00004316495900576241315.
\end{aligned}
$$

The Lean file proves `0 ≤ D65537 < 1`. It also checks the complete master expression

$$
M(D)=\frac{2^{48}+1}{2^{48}}
(\beta_3\beta_7\beta_{31}\beta_{127})
\left(\beta_{8191}\beta_{131071}\beta_{524287}
\frac{536870912}{536870911}\right)
\left(1+\frac1{125000\cdot5000}\right)\frac1{1-D}
$$

using these existing root weights:

| Root | Exact beta weight |
| --- | --- |
| 3 | `3570432 / 2116457` |
| 7 | `892608 / 777545` |
| 31 | `228507648 / 221279615` |
| 127 | `1` |
| 8191 | `1` |
| 131071 | `2097152 / 2097135` |
| 524287 | `262144 / 262143` |

The exact result is

$$
M(D_{65537})=
\frac{22357830991451295401060877104093884075674841078667751251934969856}
{11178920088424114754398442227993823150663820522417336405029296875}
<2.
$$

Its decimal value is approximately `1.99999917832877760533`, with a margin below 2 of approximately `8.2167122e-7`. For comparison, the old generic envelope gives approximately `2.00001952611064715`, above 2. These decimals were independently reproduced with exact Python rational arithmetic; the Lean certificate itself proves the strict inequality over rationals.

## Checked declarations

All declarations below are in `OMA.MandatorySmoothCorrection`.

| Theorem | Result |
| --- | --- |
| `sum_le_budget_sub_add` | Generic finite mandatory-element correction |
| `leafWeight_nonneg` | Nonnegativity for integers at least 25000 |
| `leafWeight_le_envelope` | The reciprocal envelope at 25000 |
| `smooth_sum_le_corrected_bound` | The concrete residue-sensitive sum bound from explicit admissibility, membership, and reciprocal-budget hypotheses |
| `correctedLeafBound_eq` | Exact reduced fraction for the new constant |
| `correctedLeafBound_nonneg` | The new constant is nonnegative |
| `correctedLeafBound_lt_one` | The new constant is less than one |
| `corrected_master_lt_two` | The existing master expression with the new constant is strictly less than two |

## Integration with the existing reduction

The source audit used [the reduction at upstream commit 1a039851](https://github.com/lefttosolve2/open-math-agents/blob/1a039851f193629fcbde82ea9522197521a0aa83/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H2.R1.H2.R1.lean). Its file SHA-256 is:

```text
952fa07266f5eda225395b81d7d6e76e999f94593b70d859ed58f43d874c16a4
```

Despite its name, `Erdos1052C18.node_no19423_63463_s2only` has no all-residue-two hypothesis in its signature or beta construction. The stronger residue assumption is used upstream by `sumD_s2only` to produce that node's particular `hD`. The node's structural proof uses prime membership, simple/nonsimple disjointness, prime gaps, the balance equation, and the given divisibility exclusions.

**The old node cannot be called directly with the new `D`.** It hardcodes a strictly smaller constant. Copy or generalize its beta construction and invoke `masterU_48` with `correctedLeafBound`, the new uniform sum bound, `correctedLeafBound_lt_one`, and the new rational certificate. The existing parent bounds at 13947 suffice; no new table at 20699 is required.

For the intended smooth-set specialization, use

```text
admissible u := u ≠ 0 ∧ u ≠ 1 ∧
  ∀ p, p.Prime → p ∣ u → p ∈ S.
```

The existing least-prime-factor argument in `sumD_thin25` gives `u ≥ 25000`. Apply `Erdos1052C7.smooth_recip` to `insert 1 U`, then `Erdos1052C18.prod_recip_25000`, to obtain the universal reciprocal budget. A proof of `65537 ∈ S`, together with the primality information in `hS`, makes `65537` admissible. These assembly steps are source-audited guidance; the complete wrapper has not been compiled here.

## Reproducing the local check

Pinned environment:

- Lean **4.33.1**, compiler commit `819816b2e0a3bf405af45ae5c7af2491d8f5bee6`.
- Mathlib commit `0df444a360eaa60ab8c11dca51a86af692955474`.
- Formal Conjectures commit `9097e2f90e66d2f6244209cb1c07f7120d17ec53` supplies the Lake workspace.

The file imports only:

```lean
import Mathlib.Data.Rat.Defs
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
```

From that configured Lake workspace, run:

```sh
lake --no-cache env lean -j 2 -DwarningAsError=true /absolute/path/to/MandatorySmoothCorrection.lean
```

The local command exited **0** without new downloads or dependency builds. Its eight `#print axioms` diagnostics each reported exactly `[propext, Classical.choice, Quot.sound]`. There are no proof holes, custom axioms, or native-decide proofs. The diagnostics are included for research reproducibility and would need removal when incorporating helpers into a desk proof file.

Checked source SHA-256:

```text
cbff0480adad67e87e26a047a60dc20264f35eb833b4a18b16663e2ea43e84ba
```

The remaining work is to replay the reported membership lemma, assemble and check the number-theoretic wrapper with the generalized node, and address the independent `64 ∣ a` branch. No claim of full-target closure follows from the helper alone.


