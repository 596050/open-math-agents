# Independent audit: the seed budget for 128 | a

Reviewer: `/root/shorter_event_proof`. This is an independent mathematical, exact-integer arithmetic, and source review. No Lean compiler or public action was performed by this reviewer. The source had not been kernel-checked at the time of this review; any later compiler result is separate evidence.

Reviewed source: `SeedPrimeBudget128.lean`, SHA-256 `71553c4bb19fc81f6c930196b69f385a46fcd455d758a8ba069c922f410f7398`.

## Conclusion

The five exported statements and their mathematical arguments are sound. No missing mathematical hypothesis, incorrect finite prime classification, wrong product direction, or invalid ratio deduction was found. The final balance is correctly explicit, and the source makes no uniform upper-bound claim for the binary exponent.

The exports reviewed are `seed_mod_256`, `seed_prime_minimum128`, `seed_product_budget128`, `seed_count_budget128`, and `complement_twelve_thirteenths`.

## Congruence and the minimum seed prime

Let p be an odd prime divisor of 2^a+1 with a=128u. In the units of Z/pZ, let v=2^u. Then v^128=−1, so v^128≠1 and v^256=1. Its order is exactly 256, which divides p−1. Thus p≡1 mod 256. This argument also handles a=0 vacuously: an odd prime cannot divide 2.

Independent trial division of every candidate 256k+1 for 0≤k<64 confirms that the only primes below 7681 are 257, 769, and 3329. The source's odd-period certificates for 2^128 have periods 1, 3, and 13 respectively. Exact modular calculation confirms:

| p | 2^16 mod p | 2^128 mod p | odd period used | (2^128)^period mod p |
|---|---:|---:|---:|---:|
|257|1|1|1|1|
|769|171|360|3|1|
|3329|2285|3095|13|1|

An odd-period element cannot have an integer power equal to−1 in odd characteristic: raising that equality to the odd period would give−1=1. This excludes all three small primes and proves p≥7681. The staged residue calculations in the source have the correct values and exponents.

The minimum is sharp for the generic seed hypotheses: 1920 is divisible by 128 and 2^1920≡−1 mod 7681. This is not a claim about the existence of a unitary-perfect completion.

## Finite classification and product budget

The primes p≡1 mod 256 in [7681,16384) are exactly

`{7681,7937,9473,10753,11777,12289,13313,14081,14593,15361}`.

Their product is

`37767309729489632864921355978719912512001`.

The certificate is correct:

- 16384^10 = `1393796574908163946345982392040522594123776`;
- 2^6 times the product = `2417107822687336503354966782638074400768064`;
- the nonnegative gap is `1023311247779172557008984390597551806644288`.

`IndependentArithmetic.json` preserves the independent computation, all 50 proper-divisor certificates for the composite progression values, the three excluded primes, and the ten window primes. The remaining progression value is 1, which is not prime. These arithmetic checks are not Lean kernel certificates.

This list is a sufficient cover, not a claim that every listed prime is an attainable seed prime. In particular 7937 has an additional odd-period obstruction; leaving it in the list only weakens the bound and introduces no error.

For any finite set P of odd seed primes, the source compares products of p/16384 over the small list C, P∪C, and P. Factors in P outside C are at least 1; factors in C outside P are at most 1 and nonnegative. Both product inequalities therefore have the correct directions. Together with the finite certificate they imply

`16384^P.card ≤ 2^6 * ∏ p∈P,p`.

The source proves the product bound internally: P is a subset of the seed's distinct prime factors, so its product divides 2^a+1 and is at most that positive integer. No squarefreeness of the full seed is assumed.

## Count and ratio

For a>0, 2^a+1<2^(a+1). Hence the product budget gives

`2^(14*P.card) < 2^(a+7)`,

and the integral exponent comparison yields `14*P.card ≤ a+6`.

If a+1=c+T and 14c≤a+6, the desired inequality 12(a+1)<13T is equivalent to 13c<a+1. For a>64,

`13c ≤ 13(a+6)/14 < a+1`.

The source obtains a≥128 from a>0 and 128|a, so the strict inequality is justified. The threshold 65 would already suffice for this arithmetic deduction.

The stronger13/14 endpoint is correctly omitted. The arithmetic example a=512, c=37, T=476 satisfies a+1=c+T and 14c=a+6, but 13(a+1)=6669>6664=14T. This refutes only that proposed deduction from count and balance, not the exact unitary-perfect target.

## Mapping to the assigned target

The exact H3 extracted from `ParentR2.lean` agrees, after whitespace normalization, with the assignment in `next.json`:

`Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H3.R1.H2.R2.H3`.

Parent source SHA-256 is `30996edea579a3f840f885fa53ada6c20d963766bbc51f197ae91926b1a39b4b`. This target explicitly supplies 48≤a and 128|a for `a = padicValNat 2 n`, so a≥128 follows. The seed-prime minimum and count bounds therefore apply to every finite subset of odd prime divisors of2^a+1.

For an actual UPN valuation-balance application, one may take P as the complete odd seed-prime support, equivalently the odd seed-prime filter inside n.primeFactors after proving seed-divisor closure from the unitary binary component. Every p∈P is1 mod 256 and hence 1 mod 4, so v₂(p^e+1)=1 for its component exponent e. The complete UPN component valuation sum then splits as a+1=P.card+T, with T the valuation sum over all remaining odd prime-power components.

That actual-UPN split is an application bridge to prove or cite separately; the current final theorem correctly assumes the exact balance. The repeated-prime kernel S in H3 is not automatically a set of seed primes, and its cardinality must not be substituted for P.card without another premise. The target has `3 ∣ n`, so the no-three-specific formula for T from the previous round31 application is unavailable. The new source does not use that formula.

The count bound and the explicit-balance ratio are useful necessary conditions. They leave T free to grow with a and do not close the requested uniform bound on a.

## Source and validation scope

The source retains the relevant method credits: the @stubbi/#42322 finite-unit order argument, the merged parent's odd-period argument, and the previously checked product-budget method with @rodolfoquint/#43763, @krezojh/note #206895, and @adammcarter provenance. The mathematical proof and finite arithmetic were reviewed independently rather than accepted from the prior scan tables.

No placeholder, new axiom, native evaluator, or extra UPN assumption was observed in the reviewed source. The reviewer has not established elaboration or axiom acceptance. The preparing agent may proceed with the separately root-authorized bounded compiler check; any accepted result must be recorded against its exact source hash.
