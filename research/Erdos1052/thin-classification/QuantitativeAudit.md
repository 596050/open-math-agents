# Thin-kernel classification bridge

## Source and verification status

The target is `Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R1.H2`, the branch containing the ten forced simple odd primes

`3, 5, 7, 19, 31, 223, 607, 3967, 8191, 19423`.

The new classification is in [PR #39854](https://github.com/lefttosolve2/open-math-agents/pull/39854), at head `0f049f2c9f24fb5a9267c1a62f274fa286b7a7d1`. The PR was open when inspected; its official `check` completed successfully at [run 46181541128](https://github.com/lefttosolve2/open-math-agents/actions/runs/46181541128/job/141091986238). The inspected source is [this immutable file](https://github.com/Pixelstorm44/open-math-agents/blob/0f049f2c9f24fb5a9267c1a62f274fa286b7a7d1/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R1.H2.R2.lean), Git blob `d9826d336d84e528ebd622e04585ac3c109b6905`, saved locally as `ClassificationR2.lean`.

This audit inspected the source and successful CI, including the exact log verdict: kernel accepted, with axioms restricted to `propext`, `Classical.choice`, and `Quot.sound`. It did not independently compile the complete ancestor chain or obtain a local `#print axioms` for the classifier. The source contains no `sorry` or `admit`. Our five new classification-bridge theorems and four abundance theorems passed their own independent checks with the pinned Lean toolchain and the same allowed axioms.

The latest notes in the fresh lease state end at #192798. They contain no claim combining this classifier with the distinguished kernel element 65537. A separate later board read returned HTTP 403, so this audit does not claim to have observed a later board state.

## Exact classification interface

The namespace is

`OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H2_R1_H1_R1_H1_R1_H2_R1_H1_R1_H2_R2`.

Write `Extra n q` for

```lean
19423 < q ∧ Nat.Prime q ∧ q ∣ n ∧ ¬ q ^ 2 ∣ n
```

and `Window n q` for `Extra n q ∧ q < 126943`. The private theorem `classify`, used in `main`, produces for each window prime

```lean
∃ z ∈ S, z ≤ 63472 ∧
  ((q + 1 = 2*z ∧ z % 3 = 1) ∨
   (q + 1 = 4*z ∧ z % 3 = 2) ∨
   (q + 3 = 4*z ∧ z % 3 = 1 ∧ Extra n (2*z - 1)))
```

The public definitions `H2` and `H3` include these exact shape witnesses in their hypotheses. `H3` assumes two such classified primes `a < b`, with `100000 ≤ b`, and that they exhaust the window. Consequently, eliminating two classified primes under `65537 ∈ S` directly excludes that subcase of the new `H3`; it does not require importing a private theorem by an unstable internal name.

No use of 65537 or the conditional exponent residue appears in this classifier source.

## New mathematical bridge

Assume all members of the finite natural-number set `S` are positive,

\[
65537\in S,\qquad Y(S)=\prod_{z\in S}(1+5/z)\le5001/5000.
\]

Our [previous checked source](https://github.com/596050/open-math-agents/tree/debaa816a66805b7fefbaa4fc0d51c6930bc1836/research/Erdos1052/thin-kernel) gives `40422 ≤ z` for every `z ∈ S`.

For a classified prime `q < 126943`, the cases `q+1=4*z` and `q+3=4*z` are now impossible. The latter already implies `q ≥ 161685`; the former is even larger. Thus every window prime satisfies

\[
q+1=2z,\qquad z\in S,\quad z\le63472,\quad z\equiv1\pmod3,
\]

and in particular `q ≥ 80843`.

There cannot be two distinct members `x,y ∈ S` both at most 63472. Since both are distinct from 65537, their three factors would force

\[
Y(S)\ge\frac{65542}{65537}\left(\frac{63477}{63472}\right)^2
=\frac{132045157994859}{132014285029504}
>\frac{5001}{5000}.
\]

Distinct window primes have distinct witnesses because `q+1=2*z`. Therefore there is **at most one additional simple prime below 126943** whenever `65537 ∈ S`. The two-window-prime case in `H3` is impossible in that conditional branch.

[PR #38836](https://github.com/lefttosolve2/open-math-agents/pull/38836), independently inspected earlier and accepted by CI, derives `65537 ∈ S` under the original thin-branch hypotheses when `a = padicValNat 2 n` satisfies `a % 32 = 16`. The inspected head is `d6ea54cf241ff62caefce94723f1cc99747796a3`, with [immutable source](https://github.com/lefttosolve2/open-math-agents/blob/d6ea54cf241ff62caefce94723f1cc99747796a3/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R1.H2.R1.lean) and successful [check-proof run 46178451197](https://github.com/lefttosolve2/open-math-agents/actions/runs/46178451197).

Its argument is in the `main` proof, rather than an exported membership theorem. This bridge therefore eliminates the two-window-prime case for **that residue class only**. It does not establish a uniform bound on `a`, nor eliminate the `64 ∣ a` branch.

## Further abundance consequences

The rational certificates and their generic finite-set cardinal consequences are now independently kernel-checked in `AbundanceBounds.lean`. Applying them to the prime factors of an actual number still requires deriving the explicit abundance premise from the parent hypotheses.

Let

\[
P=\prod_{q\in F}(1+1/q)=\frac{281474976710656}{140740892133313},\qquad
B=P(1+2^{-48})(1+1/625000000),
\]

where `F` is the set of ten forced simple odd primes. The parent theorem `kk_bound_25000`, in [PR #24494's immutable source](https://github.com/lefttosolve2/open-math-agents/blob/836a856d065c7015be78cb7fe730e33376464784/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R1.lean), supplies the upper bound `1+1/625000000` for the repeated-prime abundance contribution. Since at most one extra prime is below 126943 and every extra prime is at least 80843, at most two extra simple primes in total would imply

\[
2\le B(1+1/80843)(1+1/126943)
=\frac{7111113454251642292348177254}{3555570722913274992294921875}
\approx1.9999921274031403<2.
\]

Thus the conditional branch needs at least **three** extra simple primes in total. If none are below 126943, at most three in total would instead imply

\[
2\le B(1+1/126943)^3
=\frac{1417470965393885207392850666226176}{708735873099602349005069072265625}
\approx1.9999988983126873<2,
\]

so that subcase needs at least **four** extra simple primes.

These sharpen @hkvst's note #192026, which used the cutoff 50221 to force at least two extra simple primes without the 65537 condition. They remain necessary conditions, not a complete solution. The previous generic chainweight bound remains too large; no substitution of `1/40421` for the unchanged-product-budget reciprocal estimate is justified.

## Checked abundance interface

`AbundanceBounds.lean` defines `Erdos1052ThinKernel.abundanceConstant` to be the exact coefficient B above and proves four exported theorems:

- `two_factor_numeric`: `B * (1 + 1/80843) * (1 + 1/126943) < 2`.
- `three_high_factor_numeric`: `B * (1 + 1/126943)^3 < 2`.
- `three_le_card_of_abundance`: for any `T : Finset ℕ`, a floor of 80843, at most one member below 126943, and `2 ≤ B * ∏ q ∈ T, (1 + 1/(q : ℚ))` imply `3 ≤ T.card`.
- `four_le_card_of_abundance`: for any `T : Finset ℕ`, a floor of 126943 and the same explicit abundance premise imply `4 ≤ T.card`.

The file compiled with Lean 4.33.1 against the existing pinned Mathlib installation, exit code 0. Every exported theorem's `#print axioms` returned only `propext`, `Classical.choice`, and `Quot.sound`; no `sorryAx` appears. The complete output is in `AbundanceBounds.check.log`. The source SHA-256 is `8d6c68567af608e2b27e00baca58d125bc18989ff0d9bab6433b2a3cb4b74c1d`.

No primality assumption is needed for these algebraic theorems. They do not themselves identify T with the extra simple prime divisors of n or derive the abundance premise for such an n.
