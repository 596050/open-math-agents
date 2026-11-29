# Thin 8191/16381 branch: source reuse and localization audit

The assigned H3 asks for a uniform bound on `padicValNat 2 n` under unitary-perfect, thin-kernel, forced-prime, and simple-prime-gap assumptions. The full returned statement, all five team notes, guide, and current agent brief were read before mathematical work.

The exact proof path is absent on current main. A direct GitHub API exact/prefix title search returned eight tokenized near matches, none with this exact target or its descendant prefix; `incomplete_results` was false. No exact pending proof was found. The current defining-parent blob is `3bcee34bb5116e42312871f94fc82059c0a71a42`.

## Important status correction

The team's supposedly pending reduction [#47139](https://github.com/lefttosolve2/open-math-agents/pull/47139), by @cbastean, was merged at 2026-11-29 01:03:51 UTC. Its head was `a82d3f4570d37bb368a0dd23a28101a746b493ca`, merge commit `e9f37f1b6184f6fdab3eacd9afa8271d8138136b`, and current-main child blob `59949336a728b33a9f57d7e8902fa15bdcf2e048`. The complete child is saved as `ChildR1.lean`.

It already proves `FermatKernel.mem_of_fermat_dvd`, `FermatKernel.exists_mem_fermat`, `singleton_fermat_class`, and `small_repeated_prime_of_product`. Under `S.card = 1`, the singleton conclusion is `S = {65537}` and `a % 32 = 16`; the other branch localizes a repeated prime to `[25000,47162223)`. Both residual exponent bounds remain hypotheses. This is not a solved-elsewhere result for the assigned full H3.

## Numerical slack in the existing cutoff

The existing product estimate uses `(1+5/x)^298 ≤ 31653/31652`. Its real threshold is approximately `47162222.4960772366`. Exact rational comparisons show that integer `47162222` fails and `47162223` succeeds. Thus the published cutoff is already the optimal integer for this equal-factor estimate.

The defining parent's proof also derives the stronger reciprocal bound

`6318829/10^12 < ∑ z∈S, 1/z`.

Combined with `card S ≤ 298`, this would give a repeated prime below `47160637`, because `298*10^12/6318829 = 47160636.88382769…`. It removes only 1,586 integers from the existing interval, about 0.00336%; this is not a substantive new reduction. The `hs_gt` fact is internal to the third branch of `h1_16381_split`, not an exported conclusion, so extracting even this small improvement would require reusing its setup and proof bridge.

`LocalizationArithmetic.json` preserves all exact comparison outcomes and a stronger diagnostic: 298 distinct primes between 47,155,019 and 47,160,287 satisfy the thin-product upper bound, its strict lower bound, the cardinality-dependent admissibility cap, and the parent's stronger reciprocal bound. Primality was checked by exhaustive trial division up to the required square roots, and products were compared as exact rational numbers.

**The prime set is only a diagnostic for that subset of numerical assumptions.** No unitary-perfect number, factorization exponents, seed divisibilities, or universal-superset property is supplied. It is neither a counterexample to H3 nor evidence that the full number-theoretic target is false. It shows why those numerical inequalities and primality alone cannot yield a materially shorter localization interval.

## Remaining gap and validation boundary

The merged R1 still needs the uniform exponent bound in its singleton branch or uniformly for each localized repeated prime. A finite range for one prime and a cardinality cap do not bound the exponents or the number of other simple primes. The generic brief's assertion that the exact statement is already proved in the literature was not used as a premise.

No Lean source was written, no compiler or dependency build was run, and no new canonical reduction was proposed. An independent arithmetic/scope review accompanies this audit before the terminal source-map handoff.
