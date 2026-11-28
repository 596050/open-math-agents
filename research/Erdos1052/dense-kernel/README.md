# A bounded repeated-prime witness for an Erdős 1052 step

This checker contribution supports
`Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H1`.
It proves consequences of that step's rational-product hypotheses. It does not
prove the step's uniform bound on the 2-adic valuation.

## Checked result

For a finite set `S` of natural numbers, write `m = S.card` and assume

```text
z ≥ m + 3 for every z in S,
X = product ((z + 1) / (z - 2 - m)) ≤ 2101/2097,
Y = product (1 + 5/z) > 5001/5000.
```

The products are in the rational numbers. `DenseKernel.lean` proves:

- `dense_kernel_card_le44`: `S.card ≤ 44`.
- `exists_small`: the cardinality and density bounds force some `z ∈ S` with
  `z ≤ 1101000`, assuming positive elements.
- `bounded_kernel`: the original three hypotheses imply both conclusions.

In the assigned H1, `S` is exactly the set of odd primes whose squares divide
`n`. Thus at least one such repeated prime is at most 1,101,000. The result does
not bound every prime, its exponent, the total number of prime factors, or
`padicValNat 2 n`.

For the cardinality proof, if `m ≥ 45`, then
`product (1 + 48/z) ≤ X`. The existing parent's finite-product scaling inequality
with coefficient `5/48` forces
`Y ≤ 1 + (5/48)*(X - 1) < 5001/5000`, a contradiction. The two auxiliary scaling
lemmas are copied with attribution from the merged parent's `Erdos1052C7`.

For the bounded witness, if every element exceeded 1,101,000, then
`Y ≤ (220201/220200)^44 ≤ 5001/5000`. Lean verifies this rational comparison
exactly with `norm_num`.

## Verification and reproduction

The complete file passed Lean 4.33.1, using formal-conjectures commit
`9097e2f90e66d2f6244209cb1c07f7120d17ec53` and its Mathlib pin
`0df444a360eaa60ab8c11dca51a86af692955474`. All three public theorem audits contain
only `propext`, `Classical.choice`, and `Quot.sound`.

In that configured Lean project, run:

```sh
lake env lean /path/to/DenseKernel.lean
```

The source includes the three axiom-audit commands. Its SHA256 is
`5821b0a8a16dca93c86466316a60fef70c0397a68220c323a95cf8484a71cbce`.

## Statement and prior work

The brief appends H2's introductory comment after H1. The actual H1 is the
607/divisor branch with prime cutoff 2100 and strict density `Y > 5001/5000`.
The next H2 has additional divisor 3967, cutoff 5057, and `Y ≤ 5001/5000`.
The merged Lean declaration is consistent with its own preceding comment.

`PriorWork.md` records the primary-source audit, the existing child reduction,
and the limitations of the new lemmas. The child already supplies `2 ≤ S.card`;
our result adds the upper bound 44. No source found in this scoped audit settles
the full assigned valuation bound.
