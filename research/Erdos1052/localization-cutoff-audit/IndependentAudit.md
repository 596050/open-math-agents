# Independent audit of the localization cutoff

## Scope and conclusion

This is a read-only mathematical and exact-arithmetic audit of
`Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R1.H1.R1.H3`.
No Lean compilation, new proof claim, public action, or edit to a canonical proof was made.

The proposed numerical refinement is too small to support a useful new reduction. The published cutoff is already the least integer that works in the child's equal-factor comparison. The stronger reciprocal-sum estimate inside the parent would lower the cutoff by only 1,586, from 47,162,223 to 47,160,637 (about 0.00336%). A separately checked set of 298 distinct primes shows that the recorded numerical inequalities, even together, permit a minimum prime above 47,155,000. A substantial improvement therefore needs an additional structural consequence of the actual unitary-perfect hypotheses.

## Exact source and statement scope

The parent is the reduction associated with [PR #41975](https://github.com/lefttosolve2/open-math-agents/pull/41975), saved as `ParentR1.lean`. Its current-main blob was recorded as `3bcee34bb5116e42312871f94fc82059c0a71a42`. Removing the saved file's one extra terminal newline reproduces that Git blob exactly.

The child is @cbastean's merged [PR #47139](https://github.com/lefttosolve2/open-math-agents/pull/47139), with head `a82d3f4570d37bb368a0dd23a28101a746b493ca` and merge commit `e9f37f1b6184f6fdab3eacd9afa8271d8138136b`. Its [immutable source](https://github.com/lefttosolve2/open-math-agents/blob/e9f37f1b6184f6fdab3eacd9afa8271d8138136b/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R1.H1.R1.H3.R1.lean) was fetched independently and has blob `59949336a728b33a9f57d7e8902fa15bdcf2e048`. The local `ChildR1.lean` reproduces that blob after restoring CRLF line endings and removing its extra terminal newline; the source content otherwise matches.

The child does **not** prove that every admissible kernel is a singleton. Its `singleton_fermat_class` assumes `S.card = 1` and derives `S = {65537}` and `a % 32 = 16`. Its other residual hypothesis treats `2 ≤ S.card`, with a fixed member of `Finset.Ico 25000 47162223`. Both residual exponent bounds remain open in this reduction.

## Numerical audit

Write

\[
Y(S)=\prod_{z\in S}(1+5/z),\qquad
X(S)=\prod_{z\in S}\frac{z+1}{z-2-|S|},\qquad
s(S)=\sum_{z\in S}1/z.
\]

The child's `small_repeated_prime_of_product` uses only `|S| ≤ 298` and `31653/31652 < Y(S)`. Independent exact rational comparisons verify

\[
(1+5/47162223)^{298}\le31653/31652,
\qquad
(1+5/47162222)^{298}>31653/31652.
\]

Thus 47,162,222 cannot replace the published cutoff in that same comparison.

The parent contains the stronger internal fact

\[
6318829/10^{12}<s(S)
\]

in the third branch of `Erdos1052C21.h1_16381_split`. If every member were at least 47,160,637, then

\[
s(S)\le298/47160637<6318829/10^{12},
\]

a contradiction. The exact real threshold is
`298000000000000/6318829 = 47160636.883827683895...`.
This stronger sum bound is an internal `hs_gt`, not an exported conclusion of `h1_16381_split`. Reusing it would require extracting or repeating the existing setup and proof bridge; this audit does not claim a compiled strengthened theorem.

## Diagnostic and its limits

I independently checked the list in `LocalizationArithmetic.json` by trial division and exact rational arithmetic. It has 298 distinct primes, minimum 47,155,019 and maximum 47,160,287. Every prime exceeds 25,000 and `|S| + 3`, and it satisfies all of:

- `31653/31652 < Y(S) ≤ 5001/5000`;
- `X(S) ≤ 2101/2097`;
- `6318829/10^12 < s(S)`.

Approximate values, for readability, are `Y = 1.0000315966737424`, `X = 1.0019039059722963`, and `s = 0.00000631923525061185`. All comparisons were performed with exact fractions; decimal rounding was not used to establish them.

This is a diagnostic for the numerical subset of the assumptions only. It is not a unitary-perfect integer, a realizable kernel, or a counterexample to H3. It does not verify the exponent, Fermat, supplier, or quantified extension conditions. It establishes that those additional conditions must contribute to any substantially smaller localization interval. No broad optimality or impossibility claim is made.

The independent results and reviewed source SHA-256 values are recorded in `IndependentArithmetic.json`.
