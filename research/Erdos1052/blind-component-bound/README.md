# Blind-component support bound

**Verified with pinned Lean 4.33.1.** The exact source passed with warnings as errors in 217.499 seconds. All four exported theorem audits use only `propext`, `Classical.choice`, and `Quot.sound`. The accepted source SHA-256 is:

```text
51e5ffe0d12d8f53f989755fbc701e303fd779759d8399605644690acf880ed0
```

## Scope

For any natural number n, let P be its distinct prime-factor set and e(q) its factorization exponent. The source defines:

- `blind n`: members u of P whose component 1 + u^e(u) is not divisible by 3 and has no odd prime factor congruent to 2 modulo 3.
- `repeated n`: odd members q of P congruent to 2 modulo 3 with e(q) at least 2.
- `residueOne n`: members of P congruent to 1 modulo 3.

The main theorem states:

```lean
(blind n).card ≤ (residueOne n).card + 1 +
  (∑ q ∈ repeated n, n.factorization q) / 2
```

The division is natural-number division. `card_bound_of_budget` replaces the multiplicity sum by an assumed upper bound C, leaving the conclusion `(residueOne n).card + 1 + C / 2`.

The binary source cannot be blind: its component is odd, and the prime-factor product modulo three forces a contradiction. Other blind sources are either 3, residue-one primes, or members of `repeated n`; each member of the latter set consumes at least two multiplicity units.

The `blind` and `repeated` filters match H3 of [@AlfredMelson's parent reduction #43670](https://github.com/lefttosolve2/open-math-agents/pull/43670), target `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H3.R1.H1.R2.H3`. The helper holds for every n, including zero and one. The residue-one cardinality remains uncontrolled, so this packet does not prove the uniform bound requested by H3.

## Reproduction

Use Lean `leanprover/lean4:v4.33.1` and Mathlib commit `0df444a360eaa60ab8c11dca51a86af692955474`. With that Mathlib checkout and its dependencies already built, run from the Mathlib project:

```sh
lake env lean -j1 -M2048 -DwarningAsError=true /absolute/path/to/BlindComponentBound.lean
```

The file ends with four `#print axioms` commands. Each should report only `propext`, `Classical.choice`, and `Quot.sound`. The successful local check used the direct Lean executable, an explicit `LEAN_PATH`, and a 240-second timeout; its exact command and environment are recorded in `Audit.md` and `BlindComponentBound.check3.json`.

The surrounding Formal Conjectures workspace was pinned at `9097e2f90e66d2f6244209cb1c07f7120d17ec53`. This helper imports only Mathlib, so no parent reduction build is required.

## Packet contents

- `BlindComponentBound.lean`: checked source.
- `BlindComponentBound.check3.log` and `.json`: successful compiler output and exact invocation metadata.
- `Audit.md` and `BlindComponentBound.audit.json`: scope, provenance, independent review, and validation record.
- `BlindComponentBound.check1.*`, `BlindComponentBound.check2.*`, and `BlindComponentBound.check2-input.lean`: preserved history of the initial unavailable API name and subsequent timeout.

The first attempt failed on `Finset.not_mem_empty`; the final source uses the pinned declaration `Finset.notMem_empty`. The second attempt timed out. The third accepted the unchanged final source. No new check was run while preparing this documentation.
