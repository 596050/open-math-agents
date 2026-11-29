# Independent mathematical and scope audit

Reviewed by `/root/check_prior_math`, without compilation or source edits.

- Generic helper: `SeedPrimeBudget.lean`, SHA-256 `8530ff41198e82c20de661ee476a4dd1c0bb798760717201efa6b161219f3646`.
- Concrete bridge: `SeedPrimeBudgetBridge.lean`, SHA-256 `a41a4ce5f6fd28251bd3a571104ea33a9f9c8d2980bfd18e2028b43b3b4ca1ac`.
- Inspected parent snapshot: `ParentR3.lean`, SHA-256 `506b36db3cc6f7ec531ae3fb419e70d9769f2e459cb3fcb70bcc6d898b1a921d`.

## Finding

No mathematical gap, missing target assumption, or scope overstatement was found in the four generic theorem statements or the three concrete bridge statements. This is a source and arithmetic audit, not a Lean acceptance verdict.

Independent exhaustive trial division below 128 confirms exactly the listed fourteen primes congruent to one modulo four:

`5, 13, 17, 29, 37, 41, 53, 61, 73, 89, 97, 101, 109, 113`.

Their product is `123214686833351935572985`, exceeding `2^76 = 75557863725914323419136` by `47656823107437612153849`. Consequently the normalized product over the fourteen-prime set is at least `1/2^22`.

For `f(p)=p/128`, adding members of P outside the fourteen-prime set multiplies by factors at least one; removing small primes absent from P removes factors at most one. Thus both comparisons

`product(C,f) ≤ product(P union C,f) ≤ product(P,f)`

have the correct directions. This remains valid when P omits small primes or is empty. The finset type supplies distinctness. It yields `128^|P| ≤ 2^22 product(P)` without assuming that P contains every prime divisor of the dyadic seed.

When `product(P) ≤ 2^a+1` and `a>0`, strict `2^a+1 < 2^(a+1)` gives `2^(7|P|) < 2^(a+23)`, hence the integer bound `7|P| ≤ a+22`. The strictness and integer rounding are correct.

From `a+1=|P|+T` and that count bound, `a≥126` implies `5(a+1)<6T`. The threshold matters: `a=125`, `|P|=21`, `T=105` satisfies the premises other than `a≥126` and gives equality 630=630. At 126, the extremal count 21 leaves T≥106 and 635<636. The assigned parent's `a≥125` and `a%4=2` imply `a≥126`, so the bridge has the needed strict endpoint.

## Exact parent applicability

The concrete seed set P is exactly `n.primeFactors.filter (fun p => p ≠ 2 ∧ p ∣ 2 ^ n.factorization 2 + 1)`. Membership supplies primality; the parent theorem `Erdos1052Supply.seed_prime_mod_four` supplies the residue-one class when the dyadic exponent is even.

The product-divisibility argument follows the parent's `seed_power_bound`: P is a subset of the seed's primeFactors, its product divides the product of those prime factors, and that product divides `2^a+1`. Positivity of the seed justifies the resulting inequality. This works regardless of prime multiplicities in n and does not assume seed primes are simple.

The exact parent `seed_complement_weighted_balance_mod_two` supplies `a+1=|P|+|Q|+E` under actual unitary perfection, `3∤n`, the stated parity rule for primes congruent to two modulo three, and a positive even dyadic exponent. The bridge retains those hypotheses. Its Q and E definitions are identical to the parent's H2 definitions. `Nat.factorization_def n Nat.prime_two` identifies `n.factorization 2` with `padicValNat 2 n`.

Finally, the H2 branch condition `|Q|<E` gives `|Q|+E<2E`, and therefore `5(a+1)<12E`. This is a lower bound on E in terms of a. It does not give a uniform upper bound on E or a, and does not settle H2 or the full Erdős 1052 problem. No additional singleton-kernel, simple-prime, or complete-seed-support assumption is hidden.

## Validation caveat

The generic helper's compiler status belongs to its separate recorded run. This audit did not run or infer that compiler result. In particular, **the concrete bridge has not been compiled through its original OMAReductions parent import**. Its original-import validation remains distinct from source review and from any successful minimal generic-helper check. No ancestor build, full Mathlib build, or additional compiler run was performed for this audit.
