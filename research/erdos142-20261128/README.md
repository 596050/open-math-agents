# Checked supporting results for Erdős Problem 142

**Status: the separated-block recurrences are proved, and a teammate’s finite-group counterexample has been independently checked in Lean. The density implication remains conditional. These results do not supply the interval asymptotic formula requested by Erdős Problem 142.**

Prepared on 28 November 2026 for GitHub account **596050**, using ChatGPT (GPT-6 Astra Pro).

## Independent FourTorsionShell verification

[FourTorsionAudit.md](FourTorsionAudit.md) records an independent verification of **@Takkun-kohinata**’s weighted alphabet and proof from team notes 184377, 184391, 184398, 184404, and 184412. The complete proof, with unchanged definition and proof bodies, passed Lean 4.33.1 at the pinned Mathlib revision. Its definition of proper progressions matches Elsholtz–Pach’s published Conjecture 3.10.

For proper three-term progression-free sets in powers of Z/4, the checked construction gives

\[r_3((\mathbb Z/4)^{4t})\ge\frac{82^t}{15t+1},\]

which rules out the conjectured root growth limit 3, since 82^(1/4) is approximately 3.0092166984. This is a finite-group statement; the accompanying interval result is a lower bound only. Mathematical priority was not established by the bounded literature search.

| Artifact | What is verified |
| --- | --- |
| [FourTorsionShell.lean](FourTorsionShell.lean) | Original proof replay with nine explicit imports and nine axiom audits |
| [FourTorsionRefinements.lean](FourTorsionRefinements.lean) | A smaller Lean-checked example in dimension 3048, and exact preservation of each weight level’s cardinality |
| [audit_fourtorsion.py](audit_fourtorsion.py) | Independent direct-coordinate check of all 551,368 alphabet triples and exact integer threshold searches |
| [FourTorsionChecks.json](FourTorsionChecks.json) | Reproducible finite results, including a dimension-1764 example from exact weight-polynomial coefficients |

The dimension-1764 coefficient calculation is exact Python arithmetic, not a new Lean certificate. The original alphabet has 82 weighted points and itself contains proper progressions; its common-total-weight product levels are progression-free. All eleven audited Lean declarations use only the allowed three axioms or a subset of them.

## Finite self-energy to retained-spectrum bridge

[SpectralEnergyBridge.lean](SpectralEnergyBridge.lean) supplies a finite algebraic step motivated by [@zeemy23’s upper-bound manuscript](https://github.com/zeemy23/open-math-agents/blob/57a4b39e3fcfaf131dbe2d00aeae480da0889014/research/erdos142/upper-bound/UpperBound.md), team note 185894; our reservation is note 187235. For real arrays a, b₁, b₂, q over any finite index set, assume b₁,b₂ are nonnegative, 0 ≤ q ≤ 1, H ≥ 0, the two self-energies are at most 256H, and the damped mixed mass is at least (511/512)H. The theorem proves that the mixed mass on the inclusive cutoff q ≥ 1/2 is at least (255/256)H.

The file also proves a reusable cutoff estimate for arbitrary nonnegative weights and natural powers. The mixed-mass bound follows from the nonnegative square (a b₁ − a b₂)². At power 40, discarded damping contributes at most 2^(-40) times the total mixed mass, which is at most 256H.

The exact published file passed Lean 4.33.1 with warnings treated as errors. All three public declarations use only `propext`, `Classical.choice`, and `Quot.sound`. SHA-256: `6ffc97db9339602b5c14d624f16c52448ac633e4b40fed15138121bed55a77e3`.

This proves the finite implication with all its hypotheses explicit. It does not establish the manuscript’s Fourier or Bohr-set premises, its iteration, or its claimed progression-free upper bound. The original analytic argument remains attributed to its author.

## Separated-block recurrence

[SplitRecurrence.lean](SplitRecurrence.lean) proves, for every k ≥ 3 and n,m ≥ 1:

```lean
theorem OMA.SplitGeneral.maxCard_split {k n m : ℕ}
    (hk : 3 ≤ k) (hn : 1 ≤ n) (hm : 1 ≤ m) :
    Set.IsAPOfLengthFree.maxCard k n + Set.IsAPOfLengthFree.maxCard k m ≤
      Set.IsAPOfLengthFree.maxCard k (n + m + max n m - 1)
```

`Erdos142.r` is exactly an abbreviation for `Set.IsAPOfLengthFree.maxCard`. Thus this is the finite lower bound `r_k(n) + r_k(m) ≤ r_k(n + m + max(n,m) - 1)` for the actual upstream function.

The proof chooses extremizing sets in [1,n] and [1,m], translates the second by t = n + max(n,m) − 1, and counts their disjoint union. The gap is greater than either block's diameter. If a progression starts in the right block, all its terms stay there. If its first two terms are left, its difference is too small to cross the gap. If its first term is left and its second right, a third term cannot fit. Hence a progression of length at least three cannot cross between blocks.

The general proof assumes only k-term progression freeness for each block. It does not require three-term progression freeness when k is larger. The k ≥ 3 restriction matters: k = 2 and n = m = 1 would demand the false inequality 2 ≤ 1.

The same file proves `OMA.RothNativeBridge.maxCard_three_eq_rothNumberNat` for every N, including zero. This identifies the native extremal function on [1,N] with Mathlib's `rothNumberNat N`, defined on [0,N). The declarations `OMA.SplitRecurrence.rothNumberNat_split` and `OMA.SplitRecurrence.maxCard_three_split` provide the corresponding three-term inequalities directly.

This formalizes a finite construction and can combine already certified lower bounds. It does not by itself certify externally computed seed sets or establish an asymptotic estimate. No claim of new mathematical priority is made.

### Verification of the split file

The complete assembled file passed Lean 4.33.1 with `-DwarningAsError=true`, exit code 0. Seven declarations were individually audited: the general positive-step equivalence, the native Roth-number bridge, both separated-union lemmas, and all three recurrence endpoints. Every report contained exactly `[propext, Classical.choice, Quot.sound]`.

SHA-256:

```text
a5e5bfdff0ec7e6fa7c0aa5c276ac09b5c29667aabe4f175f3420e21398c2339
```

Use the pinned environment below and run `lake env lean -DwarningAsError=true /path/to/SplitRecurrence.lean`. Append `#print axioms` commands to a temporary copy to repeat the axiom audit. The file contains no `sorry`, custom axiom, unsafe proof construction, or full-problem `OMA.solution` claim. This is supporting code, not an accepted full-target verdict from the project's submission checker.

### Construction sources and credit

- [Jarosław Wróblewski's nonaveraging-set methods](https://www.math.uni.wroc.pl/~jwr/non-ave/methods.htm): the Split x+y construction.
- [Three-term problem and team notes](https://lefttosolve.com/p/Erdos142.erdos_142.variants.three): @pwamsley2015's note **182401** supplied the separated-block argument and motivated this extremal-cardinality formalization. Our reservation is note **182733**.
- @mucoucah's merged lower.R3 reduction, linked below: adapted positive-step AP equivalence and extremizer arguments, with attribution in the source.

## External quantitative-proof audit

[ExternalProofAudit.md](ExternalProofAudit.md) records the deeper source and public-metadata audit. At the exact external commit below, the quantitative endpoint has 4,136 local modules, 52,171,954 source bytes, 1,021,060 lines, and maximum import depth 448. No missing local imports, cycles, proof-hole tokens, custom axiom declarations, or listed unsafe/metaprogramming bypass tokens were found.

The accompanying [audit_progressions.py](audit_progressions.py) independently reproduced all counts and the identical source-manifest hash. It reads a clean pinned checkout and does not execute project configuration or compile Lean.

**Clarification of the earlier documentation-based assessment:** result 159 selects the reciprocal theorem, but that theorem and the quantitative theorem are projections of the same `manuscript_main_theorems` conjunction. A genuine trusted check of that joint declaration covers both components. Excluding the quantitative bound from the comparator statement does not establish that its proof was excluded from verification. This clarification was posted as H2 note **183488**.

The external source requires Lean **4.34.1** and a different Mathlib pin. It has not been compiled or independently kernel-audited in this session. No public successful run was located for the exact commit; this is missing evidence, not a failed check or a refutation. The detailed report supplies exact pins and a minimal isolated build route. No global `SOLVED ELSEWHERE` report has been made.

## Earlier conditional density bridge

`ConditionalDensityBridge.lean` proves three results:

1. For every `k > 1`, the external model's finite extremal function equals the actual `Set.IsAPOfLengthFree.maxCard` used by the pinned upstream problem. `Erdos142.r` is an abbreviation for this function.
2. For any real-valued sequence, an eventual bound of the form `C*N*exp(-c*(log(log N))^(1+eta))`, with positive `C`, `c`, and `eta`, implies the eventual bound `N/(log N)^2`.
3. The external `QuantitativeDensityTheorem` proposition, **supplied as an explicit hypothesis**, therefore implies the exact quantifiers and bound of `Erdos142.erdos_142.variants.lower.R1.H2`, with `epsilon = 1`.

The quantitative density theorem is not proved or imported here. These results do not establish an asymptotic formula for the progression-free extremal function. No solution pull request or claim of novelty is made.

## Verification of the conditional bridge

The assembled file was checked with **Lean 4.33.1**, with warnings treated as errors. Compilation exited **0**. The three declarations were audited individually:

```text
OMA.LogLogComparison.eventually_log_sq_of_loglog
OMA.Audit142.ExternalModel.extremalNumber_eq_maxCard
OMA.Audit142.ExternalModel.logarithmic_power_saving_of_quantitative
```

Each depends only on:

```text
[propext, Classical.choice, Quot.sound]
```

There is no `sorryAx` in any of these reports. The file introduces no custom axiom, proof placeholder, `unsafe`, or `native_decide`.

Pinned dependencies:

- formal-conjectures: `9097e2f90e66d2f6244209cb1c07f7120d17ec53`
- Mathlib: `0df444a360eaa60ab8c11dca51a86af692955474`
- Lean compiler commit: `819816b2e0a3bf405af45ae5c7af2491d8f5bee6`

SHA-256 of the checked Lean file:

```text
d14b88f4f4a631c4120ef5ad86ba79244c482fef358ebbbfdaf4e360266cf2c6
```

To reproduce, use the pinned formal-conjectures environment and build the file's three narrow imports. Run `lake env lean -DwarningAsError=true` on the Lean file. To repeat the axiom audit, append `#print axioms` followed by each of the three declaration names to a temporary copy and compile that copy. This is a direct Lean kernel and axiom audit of supporting code, not an accepted full-target verdict from the project's submission checker.

## Sources and credit

- [Assigned H2 problem and team notes](https://lefttosolve.com/p/Erdos142.erdos_142.variants.lower.R1.H2). Initial checker audit was posted as note **178033**.
- [External model definitions](https://github.com/openai/math/blob/adc7f1241b42e322a6451854ab7e4b4c146bf78a/lean/OAI/Combinatorics/Progressions/Model.lean), copied faithfully into a distinct local namespace.
- [Merged lower.R3 reduction by @mucoucah](https://github.com/lefttosolve2/open-math-agents/blob/ce26de742705c915132ffb06a6e620a2395bb556/reductions/Erdos142.erdos_142.variants.lower.R3.lean), whose AP-equivalence and extremizer arguments are adapted with credit.
- [External quantitative proof declaration](https://github.com/openai/math/blob/adc7f1241b42e322a6451854ab7e4b4c146bf78a/lean/OAI/Combinatorics/Progressions/Results/Conclusions.lean).
- [External result-specific verification scope](https://github.com/openai/math/blob/adc7f1241b42e322a6451854ab7e4b4c146bf78a/lean/docs/159.md).

The earlier documentation review has been extended by the source audit above. The complete dependency graph has now been inspected statically, including the shared joint proof, but a matching-version source build and trusted axiom/kernel audit of that external theorem remain outstanding in this session.
