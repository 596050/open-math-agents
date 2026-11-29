# A finite bound for dyadic prime chains with bounded remainders

**Two helper theorems have passed Lean and a separate axiom audit. The assigned uniform bound for unitary-perfect numbers remains unproved.**

The formal source is [DyadicRemainderBound.lean](DyadicRemainderBound.lean). It proves a conditional bound for chains whose edge multipliers are powers of two. Its remainder parameter is independent of the bound on repeated-prime support in the original problem.

## The checked result

Let the finite sequence of odd primes x(0), ..., x(k) increase strictly, with x(0) = p, and suppose

$$
x(i+1)+1=2^{b(i)}x(i)\qquad(0\le i\lt k).
$$

Suppose natural-number states c(i) and a fixed M satisfy

$$
1\le c(i)\le M\quad(0\le i\le k),\qquad
c(i+1)+M=2^{b(i)}c(i)\quad(0\le i\lt k).
$$

Then

$$
\boxed{k\lt M+Mp(2M)^M.}
$$

The Lean endpoint is `OMA.DyadicRemainderBound.bounded_remainder_depth`. Its parameter called `B` is the M displayed here; it is **not** the repeated-support bound in the registered UPN target. The theorem needs no Mersenne assumption on p and no UPN assumption. All its hypotheses are explicit finite-prefix conditions.

The second public endpoint, `dyadic_exponent_unique`, proves that the inequalities

$$
M\lt 2^b c\le 2M
$$

determine b uniquely for a fixed c. Doubling a value already larger than M would exceed 2M.

## Why the bound holds

The state recurrence gives the inequalities above and the coefficient bound 2^{b(i)} <= 2M. Equal states therefore have equal next multipliers and equal successor states.

Among c(0), ..., c(M), two states agree, at indices s < t <= M. Put d = t-s. The deterministic transition makes the subsequent multiplier word periodic with period d for as long as the finite sequence is available. Meanwhile,

$$
x(s)\le p(2M)^s\le p(2M)^M.
$$

If k reached M + Mp(2M)^M, there would be at least d*x(s) periodic transitions after index s. The periodic multiplier obstruction from [PR54618](https://github.com/lefttosolve2/open-math-agents/pull/54618) would then force a later, larger prime to be divisible by x(s), which is impossible. Oddness ensures that powers of two are coprime to x(s).

The formalization includes a copy of that obstruction with attribution. Its proof body comes from intellicoins1's PR54618 at head `eae2aa4b12ab25b7abbaf9b9e40c84580c3d99eb`, blob `b2f9a5e2c96b31ded94bc61a8f7103603f58dabe`. The dyadic transition lemma and finite remainder bound are the additions here. An independent review checked the endpoint count: primes are available through s+d*x(s), and all required transitions lie strictly before it.

## Verification

- Lean 4.33.1, compiler commit `819816b2e0a3bf405af45ae5c7af2491d8f5bee6`.
- Mathlib `0df444a360eaa60ab8c11dca51a86af692955474`.
- Complete 207-line source compiled with one thread, M2048, synchronous elaboration, and warnings as errors.
- Compile time: 3.166 seconds; peak resident memory: 1,682,744 KiB.
- Source SHA256: `b5c8020022069ba414682b861ce4beb21babc3fc13ae347163f95d9c45b759a1`.
- Separate imported-module axiom audit: `dyadic_exponent_unique` uses `propext` and `Quot.sound`; `bounded_remainder_depth` uses `propext`, `Classical.choice`, and `Quot.sound`.

This is a locally checked helper. It has not been submitted as a solution of the registered H1, because its extra hypotheses have not been established for that problem.

## Rational-limit interpretation: mathematical reasoning only

For an infinite dyadic chain, put K(0)=0 and K(i+1)=K(i)+b(i). The recurrence gives

$$
\frac{x(i)}{2^{K(i)}}=p-\sum_{j=1}^{i}2^{-K(j)}.
$$

Here b(i)>=1, so the positive limit alpha exists and the tail after index i, multiplied by 2^{K(i)}, lies in (0,1]. If alpha=A/M were rational, then

$$
c(i)=Mx(i)-A2^{K(i)}
$$

would be an integer in {1,...,M} obeying the checked state recurrence. Applying the finite bound to arbitrarily long prefixes is impossible. Thus such an infinite dyadic prime chain, if it exists, has irrational normalized limit. Its prefix abundancy products telescope to (p+1)*2^{K(i)}/x(i), so their limit is irrational too.

The real-limit argument in this section is **not formalized in the Lean file**. It also does not close the UPN target: multipliers may have odd factors, and a rational product over several branches does not force each branch product to be rational. No uniform remainder window has been derived from the UPN balance.

## Why the existing side conditions do not suffice

A separate mathematical construction makes the remaining scope precise. Given increasing odd primes x(0), ..., x(j), choose the next prime r with

$$
r\equiv x(j)-1\pmod{x(j)^2},\quad
r\equiv1\pmod{x(i)}\ (i\lt j),\quad r\equiv1\pmod2.
$$

The Chinese remainder theorem gives a residue coprime to the product modulus. Dirichlet's theorem gives primes in that class above any chosen bound. Then x(j) divides r+1 exactly once, and (r+1)/x(j) is coprime to all previous chain primes. Recursion produces an infinite increasing prime chain. The relevant formal library interface is `Nat.forall_exists_prime_gt_and_modEq` in [Mathlib's pinned PrimesInAP source](https://github.com/leanprover-community/mathlib4/blob/0df444a360eaa60ab8c11dca51a86af692955474/Mathlib/NumberTheory/LSeries/PrimesInAP.lean).

Take p=7, q=5, t=6, support bound B=3, width W=1, and R={5,73}. Choose x(1)>730. For each prefix define

$$
n_k=2\cdot3^6\cdot5^2\cdot73^2\prod_{i=0}^{k}x(i).
$$

The repeated odd support is {3,5,73}; the simple odd support is exactly the chain; and the only terminal is 7. Every odd seed divisor of 3^6+1=730 is in R. Thus R is a valid seed-path barrier and is contained in the actual repeated support. The finite packing filters at (t,p)=(6,7) also hold. General and Mersenne periodic-word obstructions apply to this chain, so they do not eliminate it.

Every displayed n_k nevertheless fails unitary perfection: 13 divides 5^2+1 and hence its unitary-divisor sum, but 13 does not divide 2*n_k. These are realizations of the side conditions with **IsUnitaryPerfect deleted**, not counterexamples to the registered theorem. They also do not rule out a different UPN realization of any prefix. This construction and its side-condition audit are ordinary mathematics, not Lean-checked results in this file.

## Remaining task

The assigned leaf is `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H3.R1.H1.R1.H1.R3.H3.R2.H1`, from [PR48635](https://github.com/lefttosolve2/open-math-agents/pull/48635). PR54618's checked reduction leaves two inputs: a bounded next-prime option available at arbitrarily large realization depths, and the exclusion of an infinite sequence with every prefix realizable by an actual UPN. Its first input does not require every child to be bounded.

Neither assertion is proved here. A further argument must use the full unitary-perfect balance to supply a uniform restriction absent from the relaxed prime-chain model.
