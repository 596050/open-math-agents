# Independent review — finite carry certificate shortening

## Outcome and exact revision

The mathematical and source-interface review is clean at candidate SHA-256
`49b3fe2ab7d30100f983f20b0fd22e10f41f636606cda917a03d8a2bc50a0531`.

No missing prime case, unsupported assumption, truncation issue, or endpoint gap was found. This review did not compile the source, mutate a Lean file, or perform a new numerical certificate computation. It is not a claim of full Lean acceptance.

The exact target is `OMA.R_Erdos396_erdos_396_R1_H2_R3_H2_R1.H1`, as defined in the saved merged `Parent396.lean`: for every 5≤k≤16, a witness n>k must satisfy the small-prime sum bound and the large-prime individual-factor bound, both against the same finite carry count.

## Reused certificate

I independently compared the entire source segment from `private def witness` through `witnessDivides`, stopping before the new `full_carries`. It is byte-identical to the corresponding segment of `ReusedCertificate39134.lean` (2,150 source characters in that segment).

This preserves the witness 20021368432952099, the 74 prime-power table, primality certificates, carry lower bounds with truncation 58, pairwise coprimality, full product identity, and divisibility of the descending factorial of length 17 into the central binomial coefficient. The candidate credits @Genbox and the existing #39134 consolidation; it also preserves credit to @Salofe's refined certificate and the original witness source.

Thus the new mathematical work is the general conversion from the existing divisibility certificate to the exact refined carry inequalities. It does not replace the finite certificate with an unchecked numerical assertion.

## General factorization and carry bridge

The pinned Mathlib source confirms the exact APIs used:

- `Nat.factorization_le_factorization_of_dvd_right` takes divisibility and nonzero arguments, with the valuation index named `a`. The candidate's `(a := p)` is correct.
- `Nat.descFactorial_eq_prod_range` expands n.descFactorial 17 as the product of n−i over range 17.
- `Nat.factorization_prod_apply` requires each factor to be nonzero. The candidate proves this from i<17 and the fixed witness, before using it.
- `Nat.factorization_choose'` identifies the p-valuation of choose(n+k,k) with the carries below any bound b satisfying log_p(n+k)<b.
- `Nat.log_le_self` supplies the chosen large bound b=2*witness+1, for every prime p.

The descending factorial is nonzero because 17≤witness. The central binomial coefficient is positive. Consequently divisibility genuinely gives a valuation inequality, without a hidden zero-factor exception.

Rewriting the descending factorial as a product and the central binomial as choose(witness+witness,witness) gives the full sum of the 17 p-adic valuations bounded by the exact carry count required in H1. The rewrite `Nat.factorization_def _ hp` correctly converts natural factorization multiplicities into padicValNat at a prime. Rewriting `two_mul` aligns both the carry predicate and the interval endpoint.

The huge formal interval endpoint is used through Mathlib's general Kummer theorem; the new proof contains no tactic that enumerates that interval. Full elaboration behavior remains for the conditional harness or official CI to verify.

## Both H1 clauses and all endpoints

The fixed witness is larger than every k≤16. For the first H1 clause, range(k+1) is a subset of range 17, and all summands are natural numbers. Restricting the full sum therefore proves the required inequality. The additional restriction p≤k is safely unused because the bridge is valid for every prime.

For the second clause, i≤k≤16 gives i∈range 17. The individual natural-valued summand is bounded by the full sum, hence by the same carry count. The restrictions k<p and p dividing witness−i are safely unused because this is a stronger individual bound.

The code therefore covers k=16, i=16, all smaller k in the target, and every prime, including primes absent from the stored factor table. Such absent primes are handled by the general divisibility/factorization argument; no separate case split is necessary.

## Validation and size limits

The author's recorded significant-character counts are 76,289 for the merged proof, 31,743 for the best inspected exact pending candidate, and 2,843 for this candidate. The shortening is structural: one general factorization/carry bridge replaces the expanded prime-by-prime comparison proof. It is not variable renaming or comment removal.

The author's `SourceGuard.json` and canonical lint record the exact target, unchanged certificate, forbidden-construct scan, and successful static lint. This independent review checked the mathematical bridge and pinned source interfaces; it did not repeat lint or start Lean. The final canonical file still requires official kernel/axiom validation. If the conditional bridge harness is checked separately, that validates only the new bridge under the explicit existing divisibility premise, not a fresh replay of the entire certificate.
