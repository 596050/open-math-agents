# Applicability to the sole-repeated-3 family

This is a source audit and an informal integration guide. No new Lean wrapper was compiled for this document. The checked helper files retain their exact explicit hypotheses.

## Existing balance result

The merged [reduction at commit ee388ea0](https://github.com/lefttosolve2/open-math-agents/blob/ee388ea0ff4c00c2a175439cd5ea0580828d9403/reductions/Erdos1052.erdos_1052.R1.H2.R1.lean) exports `OMA.R_Erdos1052_erdos_1052_R1_H2_R1.facts`. Its fifth conjunct is:

```lean
∀ c : ℕ, c.Prime → c ≠ 2 → c ∉ N → ¬ c * c ∣ 2 ^ m + 1
```

Under the lemma's displayed balance and kernel assumptions, specializing `N = {3}` supplies the no-square conclusion for odd primes other than 3. The binary seed `2^m+1` is odd when `m>0`; when `m=0`, it is 2. Thus 4 does not divide it in either case. The full no-square premise used by the seed-growth helpers then follows, and transfers to any divisor of the binary seed.

## Actual unitary-perfect components

The earlier checked [TwoSources.lean](../two-sources/TwoSources.lean) packet exports:

```lean
Erdos1052TwoSources.component_dvd_two_mul
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hp : p.Prime) (hpn : p ∣ n) :
    1 + p ^ n.factorization p ∣ 2 * n
```

This uses the actual upstream definition of unitary perfection through the product balance. If 3 is the unique repeated odd prime in `n`, any odd prime square dividing such a component must be the square of 3: cancel the coprime factor 2 from divisibility into `2*n`, then apply uniqueness.

For a ternary component `3^e+1`, the prime 2 needs separate treatment. An even `e` gives residue 2 modulo 4, so the no-square premise also holds. An odd `e` gives divisibility by 4, so the premise excluding every prime square other than 3 must not be used. The even branch's hypothesis `e % 4 = 2` is sufficient.

## Remaining integration work

The helper caller must still supply:

- The displayed quotient identity `x^k+1=(x+1)*q` and its divisibility alignment with the actual binary or even-exponent ternary component.
- Either the explicit valuation equality in `SeedGrowth.lean`, or one of the alternative conditions in `Addendum.lean`.
- The numerical range and exceptional-case conditions of the selected theorem.

The new lemmas give strict growth of distinct prime support away from 3. They do not provide a uniform upper bound on that support, nor a uniform exponent bound.

The odd-prime no-square mechanism is established prior work. It is also used for simple-prime successors in the earlier `simple_successor_square_forces_kernel` theorem, handed off as DONE #209354. It is not claimed as a newly solved obstruction here.
