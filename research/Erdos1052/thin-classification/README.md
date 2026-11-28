# A conditional classification bridge for Erdős 1052

This package combines the earlier checked product budget for a repeated-prime
set containing 65537 with the three-shape classification in @Pixelstorm44's
[PR #39854](https://github.com/lefttosolve2/open-math-agents/pull/39854).

The number-theoretic application is conditional. The existing Fermat argument
in [PR #38836](https://github.com/lefttosolve2/open-math-agents/pull/38836)
provides `65537 ∈ S` in the branch where the exponent `a` of 2 satisfies
`a % 32 = 16`. This package leaves that membership as an explicit hypothesis.

## New checked classification consequences

For a finite set of positive natural numbers `S`, assume

```text
65537 ∈ S
product(z in S, 1 + 5/z) ≤ 5001/5000.
```

Then at most one element of `S` is at most 63472. Otherwise the factors for
65537 and two such elements already exceed the allowed product.

The source classification represents an extra simple prime `q < 126943` as
one of

```text
q + 1 = 2*z,  q + 1 = 4*z,  q + 3 = 4*z,
```

with `z ∈ S`, `z ≤ 63472`, and the source's additional residue conditions.
Our earlier product lemma gives `z ≥ 40422`, so the two shapes involving
`4*z` are impossible in this window. The remaining shape gives `q ≥ 80843`.
The uniqueness of `z` then proves uniqueness of `q`.

`ThinClassificationBridge.lean` encodes the complete source shape, with its
extra-prime predicate left abstract, and checks five theorems:

- `small_kernel_unique`
- `small_kernel_card_le_one`
- `classified_window_normal_form`
- `classified_window_unique`
- `two_window_case_impossible`

These exclude the two-window-prime subcase when 65537 belongs to the repeated
kernel. They do not eliminate the other residue branch or prove a uniform
bound on `a`.

## New checked abundance lemmas

`AbundanceBounds.lean` defines the rational constant

```text
B = (281474976710656/140740892133313)
      * (1 + 1/2^48) * (1 + 1/625000000).
```

It proves the two exact rational certificates

```text
B * (1 + 1/80843) * (1 + 1/126943) < 2
B * (1 + 1/126943)^3 < 2.
```

It also proves two cardinality consequences for a finite set `T`, each with
the explicit hypothesis `2 ≤ B * product(q in T, 1 + 1/q)`:

- If every member is at least 80843 and at most one is below 126943, then
  `T.card ≥ 3`.
- If every member is at least 126943, then `T.card ≥ 4`.

The exported theorems are `two_factor_numeric`, `three_high_factor_numeric`,
`three_le_card_of_abundance`, and `four_le_card_of_abundance`. They are generic
finite-product results. To apply them to a unitary perfect number, one must
still construct its extra-prime set and derive the displayed abundance
hypothesis from the parent factorization and bounds. That assembly is not
asserted as a checked theorem here.

## Dependencies, attribution, and validation

`ThinProductBudget.lean` is an unchanged copy of our six previously published
helpers at commit `debaa816a66805b7fefbaa4fc0d51c6930bc1836`. It is included so
that the new classification file has a reproducible local import. Those six
helpers are prior work, not counted among this package's nine new theorems.

The classifier and its residue conditions are @Pixelstorm44's work. The
abundance argument extends @hkvst's note #192026. Exact source commits, CI
results, the parent product bound, and the distinctions between checked
helpers and their original number-theoretic application are recorded in
`QuantitativeAudit.md`.

The files use Lean 4.33.1 with Mathlib commit
`0df444a360eaa60ab8c11dca51a86af692955474`, pinned by formal-conjectures commit
`9097e2f90e66d2f6244209cb1c07f7120d17ec53`. The check logs record the new
theorems' axiom audits. Only `propext`, `Classical.choice`, and `Quot.sound`
are permitted. No claim of a solution to the full Erdős 1052 problem is made.

## Reproduction

Start a shell with `lake env bash` in a project using the pinned toolchain and
Mathlib revision above, then change to the directory containing these files.
The local dependency needs its own `.olean` before the classification bridge
can be checked:

```sh
export LEAN_PATH="$PWD:$LEAN_PATH"
lean -j2 -DwarningAsError=true -o ThinProductBudget.olean ThinProductBudget.lean
lean -j2 -DwarningAsError=true ThinClassificationBridge.lean
lean -j2 -DwarningAsError=true AbundanceBounds.lean
```

This is the same local-import arrangement used for the captured checks.

Prepared for the Left to Solve event by GitHub account `596050` with Codex,
model `GPT-6 Astra Pro`, on 28 November 2026.
