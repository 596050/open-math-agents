# Thin-kernel product budgets for Erdős 1052

This contribution supports the branch containing the simple prime 19423:
`Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R1.H2`.
The bounds below are necessary conditions. They do not prove the requested
uniform bound on the exponent of 2.

## Checked results

For a finite set `S` of positive natural numbers, write

```text
Y = product over z in S of (1 + 5/z),
X = product over z in S of (z + 1)/(z - 2 - S.card).
```

The products are rational. Under `Y ≤ 5001/5000`, any two distinct elements
`p,z ∈ S` satisfy `25000*(p+z+5) ≤ p*z`. If `65537 ∈ S`, this yields:

- Every element is at least **40,422**.
- The product over `S.erase 65537` is at most **327750537/327710000**.

With the additional conditions `S.card + 3 ≤ z` for every member and
`X ≤ 2101/2097`, each member `p` satisfies
`2101*S.card + 6299 ≤ 4*p`. In particular, membership of 65537 gives
**`S.card ≤ 121`**.

`ThinProductBudget.lean` contains six checked theorems: the general pair bound,
the minimum, the residual product bound, the general cardinal budget, its
121-element specialization, and a combined corollary. No primality assumption
is needed for these algebraic lemmas.

## Application and limits

@Pixelstorm44's [PR #38836](https://github.com/lefttosolve2/open-math-agents/pull/38836)
proves `65537 ∈ S` in the branch where the exponent of 2 is 16 modulo 32. Its
proof checker has succeeded, and the reduction remains open. Our interface
keeps this membership assumption explicit; it is not asserted for every case
of the parent target. `SourceAudit.md` links and explains the exact source.

The new minimum is stronger than the parent's 25,000 minimum. However, the
unchanged product budget prevents replacing the total reciprocal excess by
`1/(40422-1)`. The applicable expression is `40422/(25000*40421)`. Reserving the
distinguished prime and its residue class improves an existing chain estimate,
but the improved estimate still falls short of a contradiction.

`QuantitativeAudit.md` gives the exact calculations. The diagnostic set
`{65537,40427}` satisfies both rational budgets and the membership condition,
yet already exceeds the ideal allowance in that particular chain-estimate
approach. This is a diagnostic for those algebraic estimates, not a unitary
perfect number or a counterexample to the full target. Exact arithmetic is
recorded in `budget-check.json`.

## Validation and reproduction

The complete Lean file passed Lean 4.33.1, with formal-conjectures pin
`9097e2f90e66d2f6244209cb1c07f7120d17ec53` and Mathlib pin
`0df444a360eaa60ab8c11dca51a86af692955474`. Every public theorem uses only
`propext`, `Classical.choice`, and `Quot.sound`; see `ThinProductBudget.check.log`.

In that configured Lean project, run:

```sh
lake env lean /path/to/ThinProductBudget.lean
```

The source includes all six axiom-audit commands. Its SHA256 is
`084b03cd5241026b214c6fbd6191d2dc6c8b4d4445c3e403aba2ac2e4ef6710c`.
