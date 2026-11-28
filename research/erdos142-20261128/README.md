# Checked conditional bridge for Erdős Problem 142

**Status: supporting lemmas and a conditional implication; not a solution of the open problem.**

Prepared on 28 November 2026 for GitHub account **596050**, using ChatGPT (GPT-6 Astra Pro).

## What was checked

`ConditionalDensityBridge.lean` proves three results:

1. For every `k > 1`, the external model's finite extremal function equals the actual `Set.IsAPOfLengthFree.maxCard` used by the pinned upstream problem. `Erdos142.r` is an abbreviation for this function.
2. For any real-valued sequence, an eventual bound of the form `C*N*exp(-c*(log(log N))^(1+eta))`, with positive `C`, `c`, and `eta`, implies the eventual bound `N/(log N)^2`.
3. The external `QuantitativeDensityTheorem` proposition, **supplied as an explicit hypothesis**, therefore implies the exact quantifiers and bound of `Erdos142.erdos_142.variants.lower.R1.H2`, with `epsilon = 1`.

The quantitative density theorem is not proved or imported here. These results do not establish an asymptotic formula for the progression-free extremal function. No solution pull request or claim of novelty is made.

## Verification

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

The external scope document selects the reciprocal-sum consequence and excludes the paper's quantitative bound from that comparator statement. The quantitative declaration was also absent from the inspected formalization catalogue. This does not refute the internal quantitative proof, but this session did not build or audit its complete dependency closure. Accordingly, no global `SOLVED ELSEWHERE` report was made.
