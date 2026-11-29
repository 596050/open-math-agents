# Independent arithmetic, bridge, and reduction review

## Outcome and revision scope

The mathematical and static review is clean: no missing supplier case, unsupported target assumption, or gap in the final case split was found.

The complete bridge and canonical reduction were reviewed at SHA-256 **`0cab47f68f0c7da38a6eb31cb465a328a3b1d01d3382efd086cd321f25be9fa7`**. The current submission revision is **`b20add9f7be147961dfb4f9dbf618cbe9830c2a4e03652e01988f8082f1a3a12`**. Root and the author report that the sole subsequent change replaces the numeral coprimality proof `by norm_num` with `(by decide : Nat.Coprime 2 19)`. Root independently kernel-checked that exact side condition in 3.569 seconds with no axioms; the `CoprimeCertificate` files preserve that check.

**This is a mathematical and static review, not certification that the complete Lean submission compiles.** The whole repaired arithmetic file and canonical ancestor-import environment remain unverified locally after the bounded/killed runs. The independent reviewer performed no compilation. Static lint passed separately, as recorded in `canonical-lint.json`. Official CI must establish full kernel acceptance.

## Arithmetic and supplier coverage

The nine forced simple primes are `{3,5,7,19,31,223,991,1783,7927}`. Their normalized product is exactly `536870912/268542979`, leaving abundance budget `107523/268435456`. Hence every additional simple prime is at least `ceil(268435456/107523) = 2497`.

The new supplier lemma has explicit hypotheses: the supplier is prime, is at least 34959, its successor is divisible by 19 but not by 19 squared, and each odd prime factor of its successor is 19, 1783, or at least 2497. Under a hypothetical supplier below 94885:

- A pure power-of-two remainder gives exactly exponents 10 and 11, hence 38911 or 77823. These are composite: `38911 = 167*233` and `77823 = 3*25941`.
- A remaining factor 19 contradicts the square restriction.
- A remaining factor 1783 forces the remaining multiplier to be one, hence `67753 = 7*9679`.
- A remaining factor at least 2497 forces the supplier to be at least `38*2497 - 1 = 94885`.

This accounts for every remainder case in the copied `split_odd` and `odd_prime_factor` decomposition. Those helpers are correctly attributed to the ancestor's `Erdos1052C9` namespace.

With `d = 17`, the leaf budget is `D = 1400/9351921`. Using the original masterU constants and all original weights except the strengthened source-of-19 chain weight gives exactly

`694736508789341801124692856873680896 / 347369025471577397554265129620931175`.

Its difference from 2 is the positive rational

`1542153812993983837402368181454 / 347369025471577397554265129620931175`.

## Actual-assumption bridge

The bridge preserves the mandatory parent import and reuses public `setup7`, `facts`, `S_abund`, `admissibleBudget`, and `masterU` lemmas from the same import chain as merged #42046.

The eight smaller core primes are simple because the existing repeated-prime floor is at least 2100. Simplicity of 7927 is an explicit actual-target premise, and the bridge uses it to derive membership of 7927 in the simple-prime set. The nine-prime product bound is applied only to a proved subset of that set.

The low supplier-factor classification correctly uses the stronger `hN7` bound to exclude repeated factors below 2497. The old bound of 2100 would have been insufficient. The exported `member_floor` conclusion is 7927, which is sufficient; 8929 is a stronger arithmetic consequence, not its exported statement. Unique suppliers exclude the core possibilities 3, 5, 7, 31, 223, and 991. Core prime 7927 already lies in the at-least-2497 alternative.

The source-of-19 change propagates consistently through the weights for 3, 5, and 19. Other weights are unchanged. The `admissibleBudget` application with `d = 17` follows from `14 ≤ S.card`; all required inputs to `masterU` match the resulting budget and weight expression. No additional unresolved theorem is assumed.

The now-unused node `hgap` parameter, its call argument, and the unused local proof were removed consistently. Both inherited 2,000,000-heartbeat scopes are present. The actual small-prime-gap premise remains intact where needed for the small-prime classification and exclusion of 607.

## Canonical reduction statements and main

The canonical namespace, import, and final target are correct. Only `H1` and `H2` are declared as definitions; there are no retained diagnostic commands or forbidden proof placeholders.

Both hypotheses preserve the original parent H2's complete premise prefix, adding only:

- H1: `S.card ≤ 10`, leaving the original sizes 8–10.
- H2: `11 ≤ S.card` and `S.card ≤ 13`, leaving sizes 11–13.

The final theorem first derives `S.card ≤ 13` from the actual unitary-perfect assumptions and the explicit simple-7927 premises. It splits at 10, applies the appropriate residual exponent bound, and combines the constants with `max`. This covers every original case after excluding cardinality 14.

The substantive advance is the new cardinality exclusion. The two residual uniform exponent bounds remain open; the reduction does not independently prove either bound or the full Erdős 1052 conjecture. Original attribution to @CBaquero's #42046 and its cited notes 196428, 196332, and 197542 is retained.
