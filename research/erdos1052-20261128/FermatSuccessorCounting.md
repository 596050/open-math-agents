# Five reserved Fermat successors and seed-prime multiplicities

## Result and scope

[FermatSuccessorCounting.lean](FermatSuccessorCounting.lean) contains conditional helpers in namespace `OMA.FermatSuccessorCounting`. For a finite set `S` satisfying the explicit membership and admissibility assumptions below, the new conclusions are

$$
\operatorname{card}(S)\le119,
\qquad
v_r(m)+6\le\operatorname{card}(S),
\qquad
v_r(m)\le113.
$$

The last two conclusions concern every prime `r` with

$$
m\equiv16\pmod{32},\qquad r\equiv2\pmod3,\qquad r\mid2^m+1.
$$

Here `v_r(m)` is Lean's `padicValNat r m`. In the intended unitary-perfect-number (UPN) application, `m` is the exponent of 2. The file assumes that the required successors belong to `S` and that every residue-two prime divisor of `2^m+1` belongs to `S`. **The full UPN adapter has not been kernel checked. A uniform upper bound on `m` remains open.** These are research helpers for the thin 607/3967/19423 branch, rather than a solution of its assigned exponent-bound target.

## A cardinality cap from three factors

The theorem `card_le_119` assumes

$$
65537,\ 4365089,\ 58689313\in S,
$$

and, writing `s = S.card`,

$$
z\ge s+3\quad(z\in S),
\qquad
\prod_{z\in S}\frac{z+1}{z-2-s}\le\frac{2101}{2097}.
$$

All factors have positive denominators and are at least 1. If `s ≥ 120`, the product is therefore at least the three-factor product

$$
\prod_{z\in\{65537,4365089,58689313\}}\frac{z+1}{z-122}
=\frac{33918779824629624}{33854097023593049}
>\frac{2101}{2097}.
$$

The exact positive difference is

$$
\frac{223445679325579}{70992041458474623753}.
$$

This contradicts admissibility and gives `s ≤ 119`. The helper does not require a separate primality assumption on the members of `S`.

## Two exact odd-period exclusions

Define the five-element set `successorPrimes` by

$$
P=\{4365089,\ 58689313,\ 38899171806337,\ 731762088686190817,
\ 7941317009635833532183463618657\}.
$$

These are the five odd prime factors of `65537^16 + 1` used in @AlfredMelson's [PR 41447 source][successors]. Their primality certificates and component-divisibility machinery are existing work.

The new generic helper `not_dvd_seed_of_odd_period` uses the following elementary obstruction. If `q > 2`, `16 ∣ m`, and an odd `t` satisfies

$$
(2^{16})^t\equiv1\pmod q,
$$

then `q` cannot divide `2^m + 1`: otherwise `2^m ≡ -1`, whose odd `t`th power is `-1`, while the period identity makes the same power equal to 1.

The two exact modular certificates in the source are

$$
2^{16\cdot136409}\equiv1\pmod{4365089}
$$

and

$$
2^{16\cdot248166156551119797880733238083}
\equiv1\pmod{7941317009635833532183463618657}.
$$

Both displayed multipliers of 16 are odd. The concrete declarations `nonseed4365089` and `nonseed7941317009635833532183463618657` prove these exclusions with `reduce_mod_char`. They certify sufficient odd periods; no assertion that these periods are minimal is needed.

The other three members of `P` are all 1 modulo 3. Consequently no member of `P` can be a residue-two prime divisor counted by the seed-layer argument: two fail seed divisibility, and three fail the residue condition. This is the content of `seed_not_mem_successorPrimes`.

## Reserving five elements in the layer count

The existing @Rexarrior argument in [PR 43523][layers] constructs a new residue-two seed divisor at every successive `r`-power layer. Its generic conclusion is

$$
v_r(m)<\operatorname{card}(T)
$$

whenever `T` contains every prime `q ≡ 2 (mod 3)` dividing `2^m+1`, under the displayed conditions on `m` and `r`.

The new theorem `layer_count_with_five_reserved` applies this argument to

$$
T=S\setminus P.
$$

Its explicit hypotheses include

$$
P\subseteq S
$$

and the forcing condition

$$
\forall q,\quad
q\text{ prime},\ q\equiv2\pmod3,\ q\mid2^m+1
\ \Longrightarrow\ q\in S.
$$

The preceding exclusions preserve the forcing condition after removing `P`. Since `P` has exactly five elements,

$$
\operatorname{card}(T)+5=\operatorname{card}(S).
$$

The strict layer bound then gives

$$
v_r(m)+6\le\operatorname{card}(S).
$$

Finally, `seed_multiplicity_le_113` combines this inequality with `card_le_119`. Besides the layer hypotheses, it assumes `65537 ∈ S` and the admissibility size and product inequalities. The two other memberships needed by the cardinality argument follow from `P ⊆ S`.

This bounds the multiplicity of each applicable prime factor of `m`. It supplies no bound on the possible sizes of such primes, on all remaining prime factors of `m`, or on `m` itself.

## The intended UPN adapter and upstream credit

The intended branch is the child of [PR 43160 at its accepted head][parent]. It has `65537` in the repeated-prime kernel and

$$
n.\mathrm{factorization}(65537)\equiv16\pmod{32}.
$$

In [@AlfredMelson's PR 41447][successors], `FermatSuccessors.low_dvd` makes each member of `P` divide `n`. Its generic `low_square` then makes the first four repeated using, respectively, the forbidden successor divisors

$$
17\mid4365089+1,\quad
4339\mid58689313+1,\quad
23\mid38899171806337+1,\quad
131\mid731762088686190817+1.
$$

Those four small primes are excluded by the present branch's prime gap. For the fifth member, a suitable argument uses @jaredsaintaubin's `Window1052.pairOddCollision` from [PR 39881][collision]. If the fifth member were simple, its component and the component of the simple prime 5 would both be divisible by 3, contradicting simplicity of 3. Equivalently, one may use its shared successor divisor 607 with the simple prime 19423, whose successor is `32 * 607`. The latter route requires simplicity of both 607 and 19423. These are proposed adapter steps from the exact branch assumptions; their assembly with the new helper is not kernel checked here. The seed-factor forcing condition must also be supplied.

The copied support is credited separately:

- @adammcarter: `exists_prime_mod3`, from [reduction `Erdos1052.erdos_1052.R1.H2.R1`][mod3].
- @Rexarrior: `erdos1052_fresh_layer_general` and `Erdos1052Factor.general_layer_count`, from [PR 43523][layers].
- @AlfredMelson: the five successor primality certificates and the applicable divisibility/repeatedness machinery, from [PR 41447][successors].

The standalone source relocates the support to `OMA.FermatSuccessorCounting.Support` and updates its reference to `exists_prime_mod3`. It replaces the broad `Mathlib.FieldTheory.Finite.Basic` import with `Mathlib.Algebra.CharP.Lemmas`. A short `prime_power_frobenius` proof uses `map_natCast (iterateFrobenius (ZMod r) r k) x.val`; its two uses replace the original `ZMod.pow_card_pow` calls. Apart from these recorded namespace and Frobenius substitutions, the copied proof bodies are preserved. Explicit tactic imports avoid unavailable transitive dependencies; no cache download was needed.

## Why the existing smooth correction still falls short

The mandatory-element method in [MandatorySmoothCorrection.lean](MandatorySmoothCorrection.lean) can discount all six known elements `65537` and `P`. For the existing reciprocal envelope, set

$$
E=\frac43\frac{75000}{74996},\qquad
g(u)=\begin{cases}
4/(3u-4),&u\equiv1\pmod3,\\
2/(3u-2),&\text{otherwise},
\end{cases}
$$

$$
D_6=\frac{E}{24999}
-\sum_{u\in\{65537\}\cup P}\left(\frac Eu-g(u)\right)
\approx0.00004301221459052482.
$$

The present forced simple-prime core already contributes

$$
C=\prod_{p\in\{3,5,7,19,31,223,607,3967,8191,19423\}}
\left(1+\frac1p\right)
=\frac{281474976710656}{140740892133313}
\approx1.9999516305754013.
$$

Thus even with the remaining multiplicative surcharges set to 1, the resulting numerical expression is above 2. The exact rational comparisons are

$$
C>\frac{39999}{20000},\qquad
\frac{43}{10^6}<D_6<1,
$$

so

$$
\frac{C}{1-D_6}
>\frac{39999/20000}{1-43/10^6}
=\frac{666650}{333319}
=2+\frac{12}{333319}>2.
$$

Numerically, `C/(1-D₆)` is approximately `2.000037656624277`. This is an exact-arithmetic obstruction to closing the existing estimate with these six discounts alone, not an obstruction to a stronger smooth-number estimate. The comparisons in this subsection were evaluated with Python rational arithmetic; they are not additional Lean declarations in this module.

## Verification

The complete 355-line source passed **Lean 4.33.1 with warnings treated as errors**, exit code 0, in 14.14 seconds, with no diagnostics. An independent axiom audit imported the compiled module and passed with exit code 0 in 12.38 seconds. All 11 audited endpoints use exactly `propext`, `Classical.choice`, and `Quot.sound`. The source contains no forbidden proof constructs.

The verified source has SHA-256 `2a562e551efaceef17d48224979bf00bbc85994ae267839e07ff25be37b9c820` and Git blob `89246a37d2e7ac19348e2ee133dccb7a4ecacb0a`.

This source check covers the explicit conditional helper statements. It does not supply the UPN adapter, an official accepted reduction, or the remaining uniform bound on the exponent of 2.

[mod3]: https://github.com/lefttosolve2/open-math-agents/blob/0fe7f2da8a4cf994c159e89ba84b58d29249aa06/reductions/Erdos1052.erdos_1052.R1.H2.R1.lean
[layers]: https://github.com/lefttosolve2/open-math-agents/blob/0fe7f2da8a4cf994c159e89ba84b58d29249aa06/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R1.H2.R1.H1.R2.lean
[successors]: https://github.com/lefttosolve2/open-math-agents/blob/36d30bde8f05350947983a122aa62b7d58b374ea/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H3.R1.H1.R1.lean
[collision]: https://github.com/lefttosolve2/open-math-agents/blob/41197ce3a774c427e721fc89801b1fafcb1529f9/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H2.R1.H2.R1.H1.R1.lean
[parent]: https://github.com/lefttosolve2/open-math-agents/blob/aef586d9d9eaad84360ca0aff1f9b6bd0bc3f9b0/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R1.H2.R1.H1.R1.lean
