# Core-prime budget: independent arithmetic and premise audit

Source note: **#214398 by @luismmolina**. Exact assigned H1 was read from `next.json`. This audit verifies the note's existing arithmetic and closes its premise explanation; it is not a novelty claim or a proof of the uniform exponent bound. No Lean compilation or public action was performed.

## Exact constants

For C={3,5,7,19,31,223,607}, all with exponent one,

P=product_{p in C}(1+1/p)=8388608/4196191=1115684864/558093403.

Thus 2/P=4196191/4194304=1+delta, where

delta=1887/4194304=501942/1115684864=0.0004498958587646484375.

The note's unreduced fractions are correct. The difference from 0.00045=9/20000 is exactly 273/2621440000>0.

Here “remaining components” must mean normalized factors 1+1/p^(v_p(n)), not raw divisors p^(v_p(n))+1. The product of all normalized components outside C, including the binary component, is exactly 1+delta.

## Bridge establishing the core exponents

The note's sentence “all S members are at least 128, so all seven core primes are simple” is insufficient for 223 and 607. The actual target supplies the missing admissibility bound.

Write s = |S|. The pointwise premise z >= s+3 makes z-2-s positive, and each factor (z+1)/(z-2-s) is at least 1. Therefore each individual factor is at most the product, which is at most 2101/2097. Clearing positive denominators gives

4z>=2101s+6299.

Since the exact target has s>=2, every z in S is at least 2626. Hence all seven core primes are outside S. Their primality, oddness and explicitly assumed divisibility into n, together with the exact membership equivalence p in S iff p prime, p != 2 and p^2|n, give p|n and not p^2|n. Unitary perfection implies n>0; standard factorization lemmas then give v_p(n) = 1.

Existing checked interfaces: `Erdos1052TwoSources.component_dvd_two_mul`; the private `exponent_one` argument in TwoSources.lean uses `Nat.Prime.factorization_pos_of_dvd` and `Nat.Prime.pow_dvd_iff_le_factorization`. The complete product identity is `OMA.R_Erdos1052_erdos_1052_R1.prod_eq_two_mul` in UnitaryBalance.lean, using the actual pinned upstream definition of IsUnitaryPerfect. Dividing that identity by the prime-power factorization of positive n gives the normalized product 2.

## Strict inequalities and the sharper exact bound

Let a = v2(n), B = 1+2^(-a), T be any set of additional simple odd prime divisors outside C, and R be the product of all normalized factors outside C and the binary prime. In this target a >= 48, so the binary prime is present and B > 1. The product identity gives

R=(1+delta)/B=1+delta_a,

delta_a=(1887*2^a-4194304)/(4194304*(2^a+1))<delta.

Every normalized component is at least 1, and product (1+x) >= 1+sum(x) for nonnegative x. Therefore

sum_{q in T}1/q <= product_{q in T}(1+1/q)-1 <= delta_a < delta <9/20000.

The first two bounds are weak in general. In the exact target, S has at least two repeated odd primes, none in C or T, so omitted factors are strictly greater than 1; this also makes the bound by delta_a strict. The simpler uniform claim sum_{q in T} 1/q < 1887/4194304 is valid without tracking that extra strictness.

Do not substitute a = 48 to obtain a uniform upper bound: delta_a increases toward delta as a grows. Also do not apply the reciprocal-prime sum bound to repeated primes; their normalized factors involve 1/q^e, not1/q.

## Additional-prime cutoff

For any additional simple odd prime q, 1/q < delta gives q > 4194304/1887=2222.736618971913..., hence q >= 2223. Every integer 2223 through 2236 is composite, so q >= 2237. The data artifact contains a proper divisor for each excluded integer. The original note's fourteen primes in [2100,2222] are also confirmed exactly.

This prime cutoff remains a necessary condition only. It neither bounds the number of larger prime factors nor proves the assigned uniform bound on a.
