# Checked small-core budget for Erdős 1052

This packet formalizes the product-budget observation in **@luismmolina's desk note 214398**, which explicitly marked its argument as uncompiled. It proves supporting necessary conditions for the thick 65537 branch. **It does not prove the assigned uniform upper bound on `padicValNat 2 n`.**

## Main result and exact applicability

Let

\[
K=\{3,5,7,19,31,223,607\},\qquad
C_n(p)=\frac{1+p^{v_p(n)}}{p^{v_p(n)}}.
\]

`Erdos1052CoreBudget.target_budget` assumes actual `Erdos1052.IsUnitaryPerfect n`, a finite set `S` satisfying

\[
p\in S\iff p\text{ is prime},\ p\ne2,\ p^2\mid n,
\]

the target's pointwise bounds `128 ≤ z` and `S.card + 3 ≤ z`, its rational-product bound

\[
\prod_{z\in S}\frac{z+1}{z-2-|S|}\le\frac{2101}{2097},
\]

`2 ≤ S.card`, and the seven explicit divisibilities `3|n`, `5|n`, `7|n`, `19|n`, `31|n`, `223|n`, `607|n`. These are all assumptions of the active target; no extra core-simplicity premise is required.

It proves:

1. **Exact residual product**
   \[
   \prod_{p\mid n,\ p\notin K} C_n(p)
   =\frac{4196191}{4194304}
   =1+\frac{1887}{4194304}.
   \]
2. **Every additional simple prime is at least 2237.** Precisely, a prime `q` dividing `n`, outside `K`, with `n.factorization q = 1` satisfies `2237 ≤ q`.
3. **A reciprocal-sum budget for additional simple primes.** For any finite `T ⊆ n.primeFactors \ K` whose members have exponent one,
   \[
   \sum_{p\in T}\frac1p
   \le\frac{1887}{4194304}
   <\frac9{20000}=0.00045.
   \]

The residual product includes all non-core prime-power components, including the component at 2 when present. The reciprocal sum is restricted to simple primes; it is not a bound on reciprocals of all repeated-prime bases.

## Why the core really is simple

The condition `128 ≤ z` alone would not exclude 223 or 607 from `S`. The proof therefore establishes a stronger consequence of the rational-product bound. Each individual factor is at most the whole product, since all factors are at least one. Clearing its positive denominator yields

\[
4z\ge2101|S|+6299.
\]

With `|S|≥2`, every member of `S` is at least 2626. All seven core primes are smaller than that. Their given divisibility by `n` then forces their factorization exponents to be exactly one.

The actual unitary-perfect product identity gives `∏ C_n(p)=2`. The seven core components have product

\[
\prod_{p\in K}\left(1+\frac1p\right)
=\frac{8388608}{4196191}.
\]

Dividing the whole product by this core product proves the residual identity. For any finite set of additional simple primes, its product is at most the residual product, while its product is at least one plus the reciprocal sum. The single-prime version gives `q≥2223`; the kernel-checked composite cases 2223 through 2236 strengthen this to `q≥2237`.

The reduced fractions above are exactly equal to the original note's fractions:

\[
\frac{1115684864}{558093403}=\frac{8388608}{4196191},
\qquad
\frac{501942}{1115684864}=\frac{1887}{4194304}.
\]

## Source and provenance

- `CoreBudget.lean` contains the complete new proofs and seven `#print axioms` checks.
- Its sole local dependency is `UnitaryBalance.lean`, the previously checked extraction of the exact pinned `Erdos1052.properUnitaryDivisors` and `Erdos1052.IsUnitaryPerfect` definitions, together with the product identity and its proofs from the merged `Erdos1052.erdos_1052.R1` reduction, credited to **@adammcarter**. The definitions were copied from Formal Conjectures commit `9097e2f90e66d2f6244209cb1c07f7120d17ec53`.
- `CoreBudgetArithmeticAudit.md` records the independent arithmetic and scope review.
- `CoreBudget.check1.log` records the successful compiler and axiom output. `check1-command.json` preserves the exact local invocation and dependency paths.

The core idea is credited to note 214398. This packet adds the actual-hypothesis bridge and kernel verification; it does not claim the informal arithmetic as a new discovery.

## Verification

The first bounded check completed successfully in **115.96 seconds**, with:

```text
Lean 4.33.1
Mathlib 0df444a360eaa60ab8c11dca51a86af692955474
-j1 -M2048 -DwarningAsError=true
```

All seven printed declarations—including the final `target_budget` wrapper—depend only on:

```text
propext, Classical.choice, Quot.sound
```

To reproduce, compile the supplied `UnitaryBalance.lean` in the same pinned Mathlib environment, include its output directory in `LEAN_PATH`, and run Lean on `CoreBudget.lean` with the flags above. The source retains its axiom-print commands so that verification emits the same audit.

No new Mathlib modules or cache downloads were required. No reduction or proof PR is claimed for the complete target. Its direct reduction slots were already accounted for by merged #40060 and pending #43796/#44141 at the time of this work.
