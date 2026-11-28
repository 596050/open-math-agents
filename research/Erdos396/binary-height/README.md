# Binary constraints for Erdős 396 witnesses

Let `s₂(t) = (Nat.digits 2 t).sum`, the number of ones in the binary expansion
of `t`, and let `m = k + 1` be the number of factors in the descending product.

The checked theorem `Erdos396BinaryHeight.witness_height` states

```lean
theorem witness_height {n m : ℕ}
    (hw : Nat.descFactorial n m ∣ Nat.centralBinom n) :
    2 ^ (m - (Nat.digits 2 m).sum) ≤ n + 1
```

The proof works for all natural `m` and `n`, including zero. Its stronger
intermediate statement requires `s₂(n) ≥ m - s₂(m)`. For `m = 18` (the
Erdős-396 parameter `k = 17`), it gives `n ≥ 65535`.

The file also gives an exact test at the prime 2. If `m ≤ n`, then

```text
v₂(n.descFactorial m) ≤ v₂(n.centralBinom)
    iff m + s₂(n-m) ≤ 2*s₂(n).
```

This is a necessary local test for the full divisibility problem. Passing the
test does not establish divisibility at any other prime.

## Proof and attribution

These are elementary consequences of the classical Legendre and Kummer
identities, not a claim of a new number-theoretic estimate. Mathlib supplies
the factorial identities and their proofs. Justin Dehorty's search repository
already explicitly uses the central-binomial binary identity.

1. `m!` divides every descending product of `m` consecutive integers.
2. Legendre's formula gives `v₂(m!) = m - s₂(m)`.
3. The binary case of Kummer's theorem gives `v₂(binomial(2n,n)) = s₂(n)`.
4. A binary number with `r` ones is at least `2^r - 1`.

References and the scope of the prior-work check are in `PrimaryAudit.md`.

## Checked declarations

- `two_pow_digit_sum_le`
- `centralBinom_two_factorization`
- `digit_sum_lower_bound`
- `witness_height`
- `binary_test_iff`
- `witness_seventeen_height`

All declarations are in namespace `Erdos396BinaryHeight`. The source includes
`#print axioms` commands for inspection and is a research support file, not an
upstream proof of the main problem. It contains no unproved assumption or
`sorry`. All six axiom reports contain only `propext`, `Classical.choice`, and
`Quot.sound`.

## Reproduction

Checked with Lean 4.33.1 and Mathlib commit
`0df444a360eaa60ab8c11dca51a86af692955474`, as pinned by formal-conjectures
commit `9097e2f90e66d2f6244209cb1c07f7120d17ec53`.

In a project with that Mathlib revision, run:

```sh
lake env lean -DwarningAsError=true BinaryHeight.lean
```

The captured successful output is in `BinaryHeight.check.log`.

## Limits

No new witness is constructed. This does not prove or refute the statement
that a witness exists for every `k`. The displayed lower bound alone is much
weaker than the largest currently known numerical search ranges. It is a
uniform, kernel-checked necessary constraint that can be reused in future
arguments and search certificates.

Prepared for the Left to Solve event by GitHub account `596050` with Codex,
model `GPT-6 Astra Pro`, on 28 November 2026.
