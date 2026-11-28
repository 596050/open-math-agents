# Alternation in a narrow modular window

This is supporting work for @sturdy4days's research-desk note #184906 on the
Erdős 142 prime-embedding problem, following our TAKING note #186236. Their
subsequent announcement #186478 concerns a full sharp threshold; the present
file proves only the alternation lemmas below and supplies an independent
finite test of the original proposed formula.

## Lean results

For integer representatives whose successive jumps are either `d` or `d - p`,
assume `d ≤ W`, `p - d ≤ W`, and `3 * W < 2 * p`. If the first and third points
lie in the same interval `[L, L + W]`, the two jumps have opposite types.
Consequently `a(i + 2) = a(i) + 2*d - p`. On a bounded finite progression this
gives

`a(2*j + r) = a(r) + j*(2*d - p)` whenever `2*j + r < k`.

Taking `r = 0` or `r = 1` describes the even and odd subsequences. The intermediate
point does not need an interval bound in the three-point lemma.

`Alternation.lean` contains five checked theorems. `Alternation.check.log`
records their axiom audits: all use only `propext`, `Classical.choice`, and
`Quot.sound`, and the generic recurrence lemma does not use choice. These are
supporting lemmas, not a proof of the full sharp-threshold statement or a new
proof of the catalogued H2 target.

## Finite experiment

The Python script exhaustively enumerates all nonzero residue steps and all
starting residues for every odd integer `p ≤ 151` and `4 ≤ k ≤ 12` with
`p ≥ 3*k`. Composite moduli are included.

- Parameter pairs: 578.
- Ordered modular progressions examined: 5,190,898.
- Progressions having distinct terms and both jump types: 4,252,036.
- Counterexamples in this finite range: zero.

For every tested pair, the minimum diameter among progressions with both jump
types is `floor(p/2) + floor((k-1)/2)`, both with and without requiring distinct
terms. Step `(p+1)/2` attains this diameter, starting at `0` for odd `k` and at
`(p+1)/2` for even `k`. Each tested sharp example has exactly `k` distinct points
and is integer `k`-AP-free. With exactly `k` points, the latter property is
checked by verifying that the sorted consecutive gaps are not all equal.

These computations are empirical evidence on the stated finite range. They do
not establish the formula for arbitrary parameters.

## Reproduction

The Lean file was checked under Lean 4.33.1, using formal-conjectures commit
`9097e2f90e66d2f6244209cb1c07f7120d17ec53` and its Mathlib pin
`0df444a360eaa60ab8c11dca51a86af692955474`. In that configured Lean project, run:

```sh
lake env lean /path/to/Alternation.lean
```

For the finite experiment, use Python 3 with NumPy installed:

```sh
python check_threshold.py
```

This writes `threshold-summary.json` and a detailed `threshold-results.csv`
next to the script. The recorded summary is included here.

The checked Lean source SHA256 is
`bc25369223d0375ef2194d4072c131be71bbe90267161a576a50fe23cb2132c2`.
