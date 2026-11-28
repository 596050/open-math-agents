# Erdős 1052: splitting a seed across a coprime core and tail

[CoreSeedSplit.lean](CoreSeedSplit.lean) proves a conditional arithmetic decomposition: if a positive integer `z` divides `c*s`, the factors `c` and `s` are coprime, and `s` is squarefree, then the part of `z` outside `c` is squarefree and coprime to the part inside `c`. It also proves a positive-exponent balance adapter and an exact numerical example distinguishing a unitary divisor from a powerful divisor.

**Status:** all nine declarations passed Lean 4.33.1 with warnings treated as errors. Their axiom dependencies are listed below. The file does not prove a uniform bound for `gcd c (2^a+1)`, does not prove the studied H1, and does not contain a checked adapter deriving all its premises from `Erdos1052.IsUnitaryPerfect`. The connection to the existing reductions is a source audit described separately below.

## Motivation and attribution

The motivation is **@Quasar0411's Left to Solve note 188074**, which studies the seed `2^a+1` and the odd part of a unitary perfect number. These proofs assemble existing Mathlib gcd, divisibility, coprimality, and squarefreeness lemmas. In particular, `Nat.gcd_mul_gcd_eq_iff_dvd_mul_of_coprime` supplies the underlying factorization. No mathematical priority claim or new finiteness theorem is asserted.

The source integration uses the R2 reduction credited to **@ubuwaits**, whose unitary-divisor product lemmas credit **@adammcarter**, and the R2.H1.R1 reduction from [PR #19978](https://github.com/lefttosolve2/open-math-agents/pull/19978), credited to **@justusklocke-cloud**. The exact source pin and hashes appear below.

## The conditional gcd split

Let `c`, `s`, and `z` be natural numbers satisfying

$$
\gcd(c,s)=1,\qquad z>0,\qquad z\mid cs.
$$

Put

$$
g=\gcd(c,z),\qquad t=z/g.
$$

The file proves

$$
t=\gcd(z,s),\qquad t\mid s,\qquad \gcd(g,t)=1,\qquad gt=z.
$$

If `s` is squarefree, then `t` is squarefree as well. The first identity follows from Mathlib's coprime-product gcd identity; the remaining conclusions follow by divisibility and restriction of coprimality to divisors. The joint theorem is `OMA.UnitarySeedSplit.gcd_split`.

A divisor `g` of a positive integer `z` is **unitary** when it is coprime to its complementary divisor `z/g`. Thus `gcd c z` is a unitary divisor of `z` under these assumptions. This means that each prime power occurring in `z` lies wholly in one of the two factors. It places no lower bound on the exponent of a prime in `g`.

For example, even when `c` is powerful, a prime can occur to exponent one in `z` and hence to exponent one in `g`. Here *powerful*, also called *squarefull*, means that every prime divisor occurs to exponent at least two. The gcd records support shared with the core; it need not be the squarefull part of the seed.

### Zero cases

The quotient/gcd results explicitly require `0 < z`. This hypothesis matters: with `c=z=0` and `s=1`, coprimality and `z ∣ c*s` hold, but the claimed quotient/gcd equality would be `0=1`. There is no unnecessary positivity assumption on `c` or `s`; any zero cases compatible with the stated hypotheses remain valid.

The separate theorem `gcd_mul_quotient` proves

$$
\gcd(c,z)\left(z/\gcd(c,z)\right)=z
$$

for all natural `c` and `z`, including zero. It follows directly from the fact that the gcd divides `z` and does not require coprimality or squarefreeness.

## The positive-exponent balance adapter

`seed_dvd_of_odd_balance` assumes natural numbers `a,c,s,Q` with

$$
a>0,\qquad (2^a+1)Q=2^{a+1}cs.
$$

Since `a>0`, the seed `2^a+1` is odd and is coprime to `2^(a+1)`. Cancelling that power of two gives

$$
2^a+1\mid cs.
$$

`split_of_odd_balance` combines this result with the conditional split. Its additional premises are exactly `Nat.Coprime c s` and `Squarefree s`; its output is the five-part conclusion above with `z=2^a+1`.

This adapter assumes an arithmetic balance. It does not assume or establish that any associated integer is unitary perfect. The variable `Q` is an arbitrary natural-number multiplier in its signature.

The condition `a>0` is explicit because the source reduction uses the leading factor `if a=0 then 1 else 1+2^a` in its product balance. At zero that factor is 1, whereas the expression `2^a+1` is 2. Applying the positive-exponent adapter without addressing this difference would be invalid.

## Exact squarefree-seed example

`squarefree_seed_gcd_example` proves the following conjunction in Lean:

$$
\operatorname{Squarefree}(2^{18}+1)
\quad\text{and}\quad
\gcd(625,2^{18}+1)=5.
$$

Here `2^18+1=262145` and `625=5^4`. The gcd is nontrivial even though the seed is squarefree. In particular, the gcd 5 is not a powerful integer. The squarefreeness certificate uses `decide +kernel`, and the gcd certificate uses `decide`.

This declaration proves precisely those two arithmetic facts. It does not certify a unitary perfect number, its complete factorization, or its canonical repeated core. No unitary-perfection claim is needed for the distinction illustrated by the example.

## Checked declarations and axiom dependencies

All nine declarations are in namespace `OMA.UnitarySeedSplit`. These are the exact results recorded by their `#print axioms` diagnostics; the table does not conflate a subset with the full three-axiom set.

| Declaration | Result | Reported axioms |
| --- | --- | --- |
| `quotient_eq_gcd` | `z / gcd c z = gcd z s` under coprimality, divisibility, and `z>0` | `propext`, `Classical.choice`, `Quot.sound` |
| `quotient_dvd_tail` | The complementary quotient divides `s` | `propext`, `Classical.choice`, `Quot.sound` |
| `squarefree_quotient` | The quotient is squarefree when `s` is squarefree | `propext`, `Classical.choice`, `Quot.sound` |
| `coprime_gcd_quotient` | The gcd is coprime to its complementary quotient | `propext`, `Classical.choice`, `Quot.sound` |
| `gcd_mul_quotient` | Exact product identity for all natural `c,z` | `propext`, `Quot.sound` |
| `gcd_split` | Joint five-part conditional conclusion | `propext`, `Classical.choice`, `Quot.sound` |
| `seed_dvd_of_odd_balance` | Positive-exponent balance implies seed divisibility | `propext`, `Quot.sound` |
| `split_of_odd_balance` | The gcd split specialized to that balance | `propext`, `Classical.choice`, `Quot.sound` |
| `squarefree_seed_gcd_example` | Squarefreeness of `2^18+1` and gcd with 625 equal to 5 | `propext`, `Classical.choice`, `Quot.sound` |

There are no proof holes, custom axioms, or native-decision proofs in this file. Its nine diagnostic commands are retained for research reproducibility; the file is not formatted as an `OMA.solution` desk submission.

## Source integration: audited premises and limits

The relevant step is

```text
Erdos1052.erdos_1052.R2.H1.R1.H1
```

It asks for a constant `A` bounding `gcd c (2^a+1)` uniformly over unitary perfect `n` whose canonical simple odd prime set has at least four elements. Here `a=n.factorization 2` and `c` is the product of the full powers of the odd primes occurring at least twice in `n`.

The two reduction files below were fetched at main commit `b325f6b3dda2bed9fcc6e0800048a67beaa1d888` and matched the local files byte for byte.

| Pinned source | SHA-256 |
| --- | --- |
| [Erdos1052.erdos_1052.R2.lean](https://github.com/lefttosolve2/open-math-agents/blob/b325f6b3dda2bed9fcc6e0800048a67beaa1d888/reductions/Erdos1052.erdos_1052.R2.lean) | `d22ada805ea361664505630e17ebba79bddbf2f84bfce4b5f2f684668f135539` |
| [Erdos1052.erdos_1052.R2.H1.R1.lean](https://github.com/lefttosolve2/open-math-agents/blob/b325f6b3dda2bed9fcc6e0800048a67beaa1d888/reductions/Erdos1052.erdos_1052.R2.H1.R1.lean) | `6ee23556b35a493d6e7deafd2984359c45604836c07ad37030aeac4b9895ad87` |

The public R2 facts give a route to the helper's premises:

| Needed input | Audited source route |
| --- | --- |
| `n=(2^a*c)*s` | `decompose` returns an existential finite set `S` and this identity with `s=∏ p∈S,p`. Its `c` is the exact canonical core used in the target. |
| `Nat.Coprime c s` | Every returned `p∈S` is prime and does not divide `b=2^a*c`. Hence it does not divide `c`; combine prime coprimality across the product. |
| `Squarefree s` | The returned `Finset` consists of distinct primes. Apply the squarefree-product lemma, as in Mathlib's `squarefree_primorial`. |
| `(2^a+1)*Q=2^(a+1)*(c*s)` for `a>0` | `odd_component_data` supplies a product balance equal to `2*n`. Substitute the factorization from `decompose`, commute the seed's summands, and use `pow_succ`. |
| Treatment of small exponents | `small_two_exponent` already classifies the branch `a<5` as `n=6`, `n=60`, or `n=90`. |

There are two interface limits. First, `decompose` existentially returns its set `S`; although its proof chooses the canonical simple-prime filter, its public theorem type does not expose that equality. The existential tail is enough for the generic split. A statement identifying the returned set with the canonical filter needs an additional identity lemma. Second, the finite set from `odd_component_data` need not be identified with the set from `decompose`; only its balance identity is used.

**These are source-audited assembly steps, not a compiled `IsUnitaryPerfect` adapter.** The checked file imports only Mathlib and does not import either reduction. A full integration must construct these premises and pass the relevant project checker.

The existing R2.H1.R1 proof already derives divisibility of the core by a product involving the seed and successor factors. It then uses assumed bounds on two gcds to bound the core. The new file records the seed-side unitary split; it supplies neither of those assumed uniform bounds.

Even adding an odd powerful core and exactly four simple tail primes does not make the generic conditions sufficient. For each integer `k≥1`, take `a=60k`, `z=2^a+1`, `c=z^2`, and `s=3*5*7*11=1155`. The orders of 2 modulo the four tail primes are respectively 2, 4, 3, and 10, all dividing 60, so `z≡2` modulo each of them. Hence `c` and `s` are coprime, `c` is odd and powerful, `s` is squarefree, and `z ∣ c*s`, while `gcd c z=z` is unbounded. The integer `n=2^a*c*s` has this canonical repeated core and exactly four simple odd prime factors. The generic balance also holds if its free multiplier is chosen as `Q=2^(a+1)*z*s`. This is an elementary comparison family, not a Lean declaration in this file. **It is not asserted to be a family of unitary perfect numbers or a counterexample to H1:** in the actual application, `Q` is a specific unitary-product expression, not a freely chosen multiplier.

## Reproducing the recorded local check

| Component | Pinned value |
| --- | --- |
| Lean | 4.33.1 |
| Compiler commit | `819816b2e0a3bf405af45ae5c7af2491d8f5bee6` |
| Mathlib | `0df444a360eaa60ab8c11dca51a86af692955474` |
| Formal Conjectures Lake workspace | `9097e2f90e66d2f6244209cb1c07f7120d17ec53` |
| Checked source SHA-256 | `574ba7ea71bad00b954da171330ef592ec61d793b0b415b00136f67fad93964b` |

The only import is:

```lean
import Mathlib.Data.Nat.Squarefree
```

From that configured Lake workspace, with the import dependencies available, run:

```sh
lake --no-cache env lean -j 2 -DwarningAsError=true /absolute/path/to/CoreSeedSplit.lean
```

The recorded check exited **0** with warnings treated as errors and produced the nine axiom reports above. One missing dependency, `Mathlib.RingTheory.UniqueFactorizationDomain.Basic`, was compiled offline beforehand with two threads; no new archives or cache files were downloaded. The direct Lean invocation emitted no `.olean` file. This was a check of the standalone helper and exact arithmetic example, not a full reduction import or a successful desk submission.

For the other helper in this directory, see the [mandatory smooth-element correction documentation](README.md) and [MandatorySmoothCorrection.lean](MandatorySmoothCorrection.lean).
