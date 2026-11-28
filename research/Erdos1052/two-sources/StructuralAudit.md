# Two-source obstruction for a single repeated odd prime

## Scope and attribution

The mathematical argument is from @AtTheGallows, team note #196312, following PLAN #196239. That note reported integer arithmetic checks and no Lean proof. Subsequently, note #197115 published the author's [complete balance-level structural theorem and F36 certificates](https://github.com/AtTheGallows/open-math-agents/blob/7b32763cb12a8b97f9e31b4250a6747cefae456b/research/erdos1052/Collision.lean). The present contribution independently proves the structural theorem for the actual definition of a unitary perfect number and supplies actual-UPN wrappers reusing that published F36 exclusion. The mathematical obstruction and numerical certificates remain credited to their author.

The assigned target is `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H4`. It asks for a uniform bound on `padicValNat 2 n` under a single repeated odd prime hypothesis and additional exclusions. The structural theorem and the exclusion of one valuation class do **not** establish that uniform bound.

## Verified mathematical argument

Let l and r be distinct odd primes with `l ∣ r+1`. Suppose two distinct prime divisors P,Q of a unitary perfect number n satisfy

`l ∣ P+1`, `r ∣ P+1`, `l ∣ Q+1`, and `r ∣ Q+1`.

Assume at most one odd prime has its square dividing n. In the unitary divisor identity

\[
\prod_{p\mid n}(1+p^{v_p(n)})=2n,
\]

each simple prime p contributes its own factor p+1.

If P and Q are simple, the separate factors P+1 and Q+1 force both l² and r² to divide 2n. Since l,r are odd, both squares divide n, contradicting uniqueness.

Otherwise one is repeated, say P. Then Q is simple. Since r divides Q+1, it divides n. Also r differs from P and Q: a prime cannot divide its own successor. Thus r is simple, since P is already the only possible repeated odd prime. The separate factors Q+1 and r+1 both contain l, so l² divides n. But l differs from P, again a contradiction. The proof uses no bound on the repeated prime or its exponent.

The argument also covers the zero-repeated-prime case. Distinctness from 2 follows from the fact that two distinct odd primes cannot both divide 3.

## Actual kernel-checked statements

`UnitaryBalance.lean` contains the exact definitions `Erdos1052.properUnitaryDivisors` and `Erdos1052.IsUnitaryPerfect` from pinned formal-conjectures commit `9097e2f90e66d2f6244209cb1c07f7120d17ec53`. It copies the proved unitary-divisor product identity and its prerequisites from the accepted reduction `Erdos1052.erdos_1052.R1`, credited to @adammcarter. No conjectural declaration, `sorry`, or assumed balance identity is included.

`TwoSources.lean` exports:

- `component_dvd_two_mul`: each prime-power component successor divides 2n.
- `odd_prime_dvd_of_component`: an odd prime dividing such a successor divides n.
- `odd_prime_dvd_of_simple_successor`: the simple-prime specialization.
- `square_dvd_of_two_simple_sources`: two distinct simple sources force the square of their shared odd prime into n.
- `no_two_linked_sources`: the general obstruction for l,r described above.
- `no_two_mod69`: the specialization l=3, r=23, using 3 ∣ 24.
- `at_most_one_of_unique_repeated`: the exact H4 kernel hypothesis implies the general uniqueness predicate.
- `no_two_mod69_of_unique_repeated`: the obstruction directly from unitary perfection and the exact H4 kernel hypothesis.

Both files compiled with the existing pinned Lean 4.33.1 / Mathlib installation, exit code 0. Their `#print axioms` audits use only `propext`, `Classical.choice`, and `Quot.sound`; the pure uniqueness wrapper uses only `propext`. There is no `sorryAx`. The corresponding `.check.log` files preserve all output.

Source SHA-256 values:

- `UnitaryBalance.lean`: `9c63e58109f253a680d1f09d0cf7c90300018eacbc739dca9c0643f5d020532e`.
- `TwoSources.lean`: `c1e297bfd76a22646a3787e47321362ec560ba73da49a7c7f4f44264977cbd60`.

For integration into the full repository, the new proof can import the existing upstream product theorem rather than copy its prerequisites. The standalone extraction allows an independent kernel check without importing unrelated open conjectures.

## Published Fermat factors

The two proposed primes are

\[
P=5\cdot2^{39}+1=2748779069441,
\quad
Q=3759613\cdot2^{38}+1=1033434552359452673.
\]

The [FermatSearch project factor list](https://www.fermatsearch.org/factors/faclist.php) lists both as prime factors of F36, attributing P to Seelhoff in 1886 and Q to Gostin and McLaughlin in 1981. [Wilfrid Keller's factor table, hosted by Samuel Wagstaff](https://homes.cerias.purdue.edu/~ssw/keller.html), independently records both forms and the same attributions.

The original Q discovery paper is Gary B. Gostin and Philip B. McLaughlin, Jr., *Six New Factors of Fermat Numbers*, Mathematics of Computation 38, no.158 (April 1982), 645–649, DOI [10.1090/S0025-5718-1982-0645680-8](https://doi.org/10.1090/S0025-5718-1982-0645680-8), also [10.2307/2007299](https://doi.org/10.2307/2007299). The indexed primary-paper text explicitly lists `3759613·2^38+1 | F36`. Direct retrieval of the publisher PDF was blocked; the project tables themselves were opened and inspected. This audit does not claim to have read Seelhoff's original 1886 article.

## Independent arithmetic and application

For each pair `(k,h)=(5,39),(3759613,38)`, Python exact modular arithmetic independently verified:

```python
t = k * 2**h + 1
assert k % 2 == 1 and k < 2**h
assert pow(3, (t-1)//2, t) == t-1
assert pow(2, 2**36, t) == t-1
assert (t+1) % 69 == 0
```

The first modular congruence, together with the Proth size conditions, is a primality certificate by Proth's theorem. The second verifies divisibility into F36 without constructing its billions of digits. These exact independent integer checks are stored in `F36Certificates.json`. For the final formal application we reuse @AtTheGallows's published Lucas and modular certificates, rather than duplicate them. The root agent compiled that exact source and audited its exported theorems; `Fermat36Application.lean` then compiled successfully with warnings treated as errors.

If m=v₂(n)=2³⁶u with u odd, each factor of F36 divides `2^m+1`, by the odd-power factorization of `x^u+1`. The 2-component of the unitary divisor identity therefore forces P,Q into n. Since both successors are divisible by 69, the checked structural theorem gives a contradiction.

Thus the proposed application excludes **v₂(v₂(n))=36**, including every odd multiple of 2³⁶ as v₂(n), throughout the family with at most one repeated odd prime. This is outside the parent's finite list through 32, but leaves the uniform bound in H4 unresolved.

## Final application check

`Fermat36Application.lean` imports only `UnitaryBalance` and the author's `Collision`, keeping the final dependency packet to three source files. It exports `fermat36_exclusion`, with explicit pairwise uniqueness of repeated odd primes, and `fermat36_exclusion_of_unique_repeated`, using the exact H4 kernel hypothesis. Both assume actual `Erdos1052.IsUnitaryPerfect n` and conclude `padicValNat 2 n % 2 ^ 37 ≠ 2 ^ 36`.

The final check used `-DwarningAsError=true` and exited 0. Both theorem axiom reports contain only `propext`, `Classical.choice`, and `Quot.sound`. The source SHA-256 is `50c8ce3e3e8920fc73d614549a5422406fa5ba7d2c141325cb0d695f9d4d6af0`; the output is preserved in `Fermat36Application.check.log`. The independent general structural proof in `TwoSources.lean` remains available as optional supporting verification, but is not required by these final wrappers.
