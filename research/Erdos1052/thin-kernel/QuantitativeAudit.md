# Reserving the forced kernel prime 65537

This is an independent algebraic audit of the thin-kernel idea. It assumes `65537 ∈ S`; the Fermat argument supplying that membership is separate. The report does not prove a uniform bound on the 2-adic valuation.

Source: [merged parent of PR #24494](https://github.com/lefttosolve2/open-math-agents/blob/836a856d065c7015be78cb7fe730e33376464784/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R1.lean), particularly `prod_recip_25000`, `sumD_thin25`, `sumD_s2only`, and `masterU_48`. The parent imports the finite-product scaling inequality `prod_one_add_mul_le`.

## Exact remaining budget

Put `p=65537` and assume every member of `S` is positive and

\[
Y(S)=\prod_{z\in S}(1+5/z)\le5001/5000.
\]

Dividing out `1+5/p=65542/65537` gives

\[
Y(S\setminus\{p\})\le\frac{327750537}{327710000}
=1+\frac{40537}{327710000}.
\]

The inequality `1+Σx≤∏(1+x)` for nonnegative terms therefore gives

\[
\sum_{z\in S\setminus\{p\}}\frac1z
\le B:=\frac{40537}{1638550000}.
\]

For each remaining `z`, this implies `40537*z≥1638550000`. Since

\[
40537\cdot40421=1638546077<1638550000,
\quad40537\cdot40422=1638586614,
\]

every such integer `z` is at least 40422. The reserved prime itself exceeds 40422, so this is a common lower bound for all of `S`.

More generally, reserving any subset `R⊆S` leaves product budget `(5001/5000)/Y(R)` and reciprocal budget `((5001/5000)/Y(R)-1)/5`.

## Correct smooth-number and chainweight estimates

Raising the common minimum from 25000 to `M=40422` does **not** replace the old smooth reciprocal bound `1/24999` by `1/40421`. The fixed excess `Y−1≤1/5000` remains. The correct floor-only bound is

\[
\prod_{z\in S}\frac z{z-1}-1\le\frac{M}{25000(M-1)}.
\]

Keeping the reserved prime separate improves this to `E−1`, where

\[
E=\frac{65537}{65536}
\left(1+\frac{40422}{40421}B\right).
\]

For `w(u)=4/(3u−4)` when `u≡1 mod 3`, and `w(u)=2/(3u−2)` otherwise, any finite set of nontrivial positive `S`-smooth integers satisfies

\[
\sum_u w(u)\le D_{\rm res}:=
\frac2{3\cdot65537-2}
+\frac{4\cdot40422}{3\cdot40422-4}
\left(E-1-\frac1{65537}\right).
\]

Proof: add 65537 to the finite set if absent, retain its exact residue-2 weight, bound every other weight by `[4M/(3M−4)]/u`, and apply the smooth reciprocal product bound. The Euler-product estimate uses the parent's finite-product scaling inequality on `S\{65537}`.

| Bound for the same generic chainweight sum | Approximate value |
|---|---:|
| Old general bound | 0.0000533383114619 |
| New common minimum only | 0.0000533364120991 |
| Reserved prime and its residue | 0.0000431612673739 |

The last is a real improvement, but does not make the 19423 multiplicative test close.

## Exact diagnostic showing the limitation

Take `S={65537,40427}`. Both entries are prime (checked by exact trial division), both are 2 modulo 3, and the set satisfies the minimum/denominator requirements. Its two rational budgets are

\[
Y=\frac{2649994144}{2649464299}\le\frac{5001}{5000},
\qquad
X=\frac{65538}{65533}\frac{40428}{40423}
=\frac{2649570264}{2649040459}\le\frac{2101}{2097}.
\]

Yet the two prime terms alone have chainweight

\[
\frac2{196609}+\frac2{121279}
=\frac{635776}{23844542911}
\approx0.0000266633754471.
\]

The ten forced simple primes have product

\[
P=\prod_{q\in\{3,5,7,19,31,223,607,3967,8191,19423\}}(1+1/q)
=\frac{281474976710656}{140740892133313}.
\]

Even the optimistic check `P/(1−D)<2` requires

\[
D<1-P/2=\frac{3403777985}{140740892133313}
\approx0.0000241847122994,
\]

which is already below those two weights. Thus the two rational budgets and 65537 membership alone cannot supply the needed generic chainweight estimate. Extra number-theoretic information from the full completion would be necessary.

**Scope:** this diagnostic is not a unitary-perfect completion, not a witness satisfying all of H2, and not a refutation of H2. The calculation only obstructs that particular route from the budget hypotheses to the required chainweight bound. All comparisons above use exact rational arithmetic; decimal values are for readability. No new Lean compilation claim is made by this report. Exact arithmetic output is saved in `budget-check.json`.
