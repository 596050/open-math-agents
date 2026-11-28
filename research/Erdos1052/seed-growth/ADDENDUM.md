# Complementary seed-growth lemmas

These two additional checked lemmas cover quotients not divisible by 3. They reuse the finite-set argument from `SeedGrowth.lean`, posted as DONE note #219453, and require no equality of 3-adic valuations.

## Exact hypotheses and conclusions

For natural numbers `x, k, q`, both lemmas assume:

- `1 < x` and `1 < k`.
- `x ^ k + 1 = (x + 1) * q`.
- For every prime `p ≠ 3`, `p ^ 2` does not divide `x ^ k + 1`.

The first theorem, `seed_support_grows_of_three_not_dvd_quotient`, additionally assumes `¬3 ∣ q`. The second, `seed_support_grows_of_mod_three_one`, uses `x % 3 = 1` instead. Each concludes:

```lean
((x + 1).primeFactors.erase 3).card <
  ((x ^ k + 1).primeFactors.erase 3).card
```

The factorization equation and no-square premise remain explicit. In particular, the no-square premise includes the prime 2. It should not be assumed for a ternary seed with odd exponent.

## Proof

Since `x > 1` and `k > 1`, `x ^ k > x`, so the quotient is not 1. Choose a prime divisor of the quotient. It is not 3, and it cannot also divide the old seed `x + 1`: otherwise its square would divide the new seed. The old prime support is contained in the new one, so this new prime makes the containment strict.

For the modular corollary, `x % 3 = 1` implies `(x ^ k + 1) % 3 = 2`. Thus 3 divides neither the new seed nor its quotient.

For a binary base `x = 2 ^ (2 ^ t)` with positive `t`, the modular hypothesis holds. This observation explains an intended application; this file does not separately formalize that substitution or establish a uniform upper bound on the exponent.

## Validation and reproduction

The first bounded compilation succeeded with pinned Lean 4.33.1, `-j1 -M2048 -DwarningAsError=true`, and a 45-second external time limit. Both axiom audits contain only `propext`, `Classical.choice`, and `Quot.sound`. No dependencies were built or downloaded.

The matching Mathlib and formal-conjectures commits and portable environment instructions are in [README.md](README.md). From an already configured matching Mathlib project, run:

```bash
lake env lean -j1 -M2048 -DwarningAsError=true /path/to/open-math-agents/research/Erdos1052/seed-growth/Addendum.lean
```

- Source SHA-256: `eeacd2aa2179ca446e05a5eccdc251cec1a8be47d1d63b47e8b6cff235a7c999`.
- Audit-log SHA-256: `c95e4b745a1a30ff48a6dd034705f017c3de5716a5f4e809fc959078fb05dd56`.

These are reusable conditional lemmas. The desk's uniform-bound target remains open.

The full checked proofs were posted as terminal DONE note **#220726**, following the earlier DONE #219453. `Addendum.DONE.txt` preserves the exact public handoff; only the diagnostic axiom-print commands are omitted from the checked source.
