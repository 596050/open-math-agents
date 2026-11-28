# FourTorsionShell: independent verification and finite refinements

Audit date: 2026-11-28. Prepared for GitHub account 596050 using ChatGPT (GPT-6 Astra Pro). Scope: reconstruct and compile the supplied Lean proof, audit its axioms, compare its endpoint with the primary paper, independently enumerate the finite arithmetic certificate, and examine smaller finite examples.

## Assessment

The reconstructed proof passed Lean 4.33.1 with warnings treated as errors. Its nine audited declarations use only the permitted axioms `propext`, `Classical.choice`, and `Quot.sound` (the finite `fiber_rank` lemma needs only the first and last). The supplied `ProperFree` definition matches the proper-progression convention in the published Elsholtz–Pach conjecture. Its checked `not_growth_three` endpoint therefore contradicts published Conjecture 3.10. The finite certificate also passed an independent direct-coordinate Python check.

The original construction and proof belong to **@Takkun-kohinata**. This contribution is an independent verification and a finite numerical refinement. It does not solve the interval asymptotic requested by Erdős Problem 142, establish the optimal finite-group growth constant, or establish priority.

No earlier disproof was located in the bounded primary-literature search described below. This establishes neither priority nor a complete current-status claim. The construction is attributed to the author of the supplied notes, not to this reviewer.

## Input and attribution

The input is @Takkun-kohinata's introduction, note **184375**, and source parts **184377, 184391, 184398, 184404, 184412**, preserved in the local audit record. The five parts concatenate to `FourTorsionShell.original.lean` (12,119 bytes; SHA-256 `cb900a8d4ca4ec6e330189309eaa66c66c3ff9237ec13a485a85a5ca0ec78722`). That source starts with `import Mathlib`. The published [FourTorsionShell.lean](FourTorsionShell.lean) preserves every definition and proof body verbatim. Its only changes are replacing the broad import by nine explicit Mathlib imports and appending nine axiom-audit commands.

The note itself says that the alphabet contains progressions, makes no priority claim, and separates the finite-group result from the assigned interval asymptotic. Those qualifications are correct.

## Lean replay

The working environment is Lean **4.33.1**, compiler commit `819816b2e0a3bf405af45ae5c7af2491d8f5bee6`, with Mathlib commit `0df444a360eaa60ab8c11dca51a86af692955474` from formal-conjectures commit `9097e2f90e66d2f6244209cb1c07f7120d17ec53`. The proof replay returned exit code **0**, in approximately **15 seconds**, with warnings treated as errors. Fifty-four missing imported modules were built offline first. No additional cache download was needed for that build.

The successful replay uses nine imports. An initial eight-import attempt lacked `Mathlib.Data.FinEnum`, which supplies the needed finite enumeration instance for `BitVec 4`; adding that already available import resolved the elaboration failure. No mathematical proof was changed.

Audited declarations:

| Declaration in `FourTorsionShell` | Axiom dependencies |
| --- | --- |
| `alphabet_size` | `propext`, `Classical.choice`, `Quot.sound` |
| private `fiber_rank` | `propext`, `Quot.sound` |
| `midpoint_weight`, `level_rigid` | `propext`, `Classical.choice`, `Quot.sound` |
| `group_bound`, `interval_bound` | `propext`, `Classical.choice`, `Quot.sound` |
| `exceeds_three_pow`, `no_eventual_upper`, `not_growth_three` | `propext`, `Classical.choice`, `Quot.sound` |

The finite certificates use ordinary `decide` or `decide +kernel`, not native evaluation. Source inspection found no `sorry`, added axioms, unsafe declarations, or metaprogramming escape. The axiom audit independently confirms that the checked endpoints do not depend on such assumptions. This was a Lean compiler/kernel check of the research proof, not acceptance by the Left to Solve target checker. The research files contain audit commands and are not packaged as a solution to the assigned interval target.

With the exact dependencies available, run Lean on `FourTorsionShell.lean` with `-DwarningAsError=true`. To build an importable artifact, set its directory as `--root` and write `-o FourTorsionShell.olean`; add that directory to the Lean search path before checking the separate refinements. The local successful run also used `--profile -j 2 -M 4096` and a 480-second timeout.

Published replay SHA-256: `ec0ba2764afa10e977ca92dfdcbbaa24a9c5b15125c6fc263f49ff847c998fe9`.

## Primary-paper alignment

Christian Elsholtz and Péter Pál Pach, **“Caps and progression-free sets in Z_m^n,”** *Designs, Codes and Cryptography* **88** (2020), 2133–2170, published 16 June 2020, DOI [10.1007/s10623-020-00769-0](https://doi.org/10.1007/s10623-020-00769-0).

- [Published PDF](https://link.springer.com/content/pdf/10.1007/s10623-020-00769-0.pdf).
- [Publisher HTML](https://link.springer.com/article/10.1007/s10623-020-00769-0).
- [Full-text PMC mirror](https://pmc.ncbi.nlm.nih.gov/articles/PMC7527337/).

**Conjecture 3.10**, printed p. **2140** (PDF page 8; zero-based index 7), asserts

\[
r_3((\mathbb Z/4)^n)=(3-o(1))^n,
\qquad\text{equivalently }\alpha_{3,4}=3.
\]

The introduction, printed p. **2135** (PDF index 2), specifies that proper progressions have distinct terms. Proposition 3.8 supplies the root-limit interpretation. Theorem 3.18's proved upper bound of \(3^n\) has the additional hypothesis that all nonempty fibers in its subset reformulation are subspaces; it is not an unrestricted upper bound.

The source uses

```lean
ProperFree S :=
  ∀ x ∈ S, ∀ y ∈ S, ∀ z ∈ S, x + z = y + y → x = z
```

In an abelian group, a midpoint relation with distinct endpoints has all three terms distinct: either equality between adjacent terms would force equality of the endpoints by cancellation. Thus this definition is exactly the required absence of three distinct terms. It permits order-two degeneracies \(x=z\ne y\), as the published problem does.

Mathlib's `ThreeAPFree` instead forces an adjacent equality. That is stronger in a group of exponent four. The source correctly uses its custom predicate for the finite group, and uses `ThreeAPFree` only after passing to the natural numbers, where the degeneracy disappears.

## Construction and quantified endpoint

Each point in a four-coordinate block is written \(l+2h\) with binary masks \(l,h\). The table specifies 82 points and integer weights between 0 and 15, depending only on the low mask. For every midpoint relation among alphabet points,

\[
2w(y)\le w(x)+w(z),
\]

with equality only when the endpoints coincide. Take the \(t\)-fold product and one common total-weight level. There are at most \(15t+1\) levels. For three points in that level, the sum of nonnegative coordinate deficits is zero, forcing every deficit to vanish and hence the endpoints to coincide. Injective flattening gives

\[
\forall t\in\mathbb N,\quad
r_3((\mathbb Z/4)^{4t})\ge\frac{82^t}{15t+1}.
\]

The source's `properRoth` is the finite maximum of cardinalities under the same predicate. Its `no_eventual_upper` proves that, for every positive real \(c\) with \(c^4<82\), an eventual bound \(r_3((\mathbb Z/4)^n)\le c^n\) is impossible. The proof uses the subsequence \(n=4t\) and \((15t+1)(c^4/82)^t\to0\). This suffices to refute a root limit of 3; no assumption about existence of the limit is needed in `not_growth_three`.

The source also proves a finite witness at dimension 4096 from

\[
15361\cdot3^{4096}<82^{1024}.
\]

The base \(82^{1/4}\approx3.0092166984\) is only a decimal presentation of the exact constant. The proof does not rely on floating-point arithmetic. It does not assert that this is the optimal growth constant.

The base-7 map in `interval_bound` is also sound by inspection: digits are at most 3, so sums of two digits are at most 6 and have no carries. Its endpoint is

\[
82^t\le(15t+1)\,\operatorname{rothNumberNat}(7^{4t}).
\]

This is a finite family of interval lower bounds; it does not solve the assigned interval asymptotic.

## Independent finite arithmetic check

The direct-coordinate stage of [audit_fourtorsion.py](audit_fourtorsion.py) decodes the table into four explicit coordinates modulo 4 and directly tests all \(82^3\) ordered triples. It does not invoke the source's XOR midpoint lemma. [FourTorsionChecks.json](FourTorsionChecks.json) records:

| Check | Result |
|---|---:|
| Distinct alphabet points | 82 |
| Ordered triples examined | 551,368 |
| Modular midpoint triples | 2,608 |
| Pairwise-distinct midpoint triples | 1,974 |
| Repeated-endpoint midpoint triples | 634 |
| Strict deficit for every distinct-endpoint midpoint | Pass |
| Exact dimension-4096 integer inequality | Pass |

The unsliced alphabet contains, for example, the progression \((0,0,0,0),(1,1,0,0),(2,2,0,0)\), with weights 9, 8, 9. Calling it an “82-point progression-free set” would be false. It is an **82-point weighted alphabet** whose constant-total-weight product levels are progression-free.

These computations are an independent arithmetic cross-check. The original asymptotic proof and its axiom dependencies were checked separately by the Lean replay above.

## Tighter finite dimension from the same bound

An independent exact-integer search found that the **smallest positive integer** satisfying

\[
82^t>(15t+1)81^t
\]

is **t = 762**, giving dimension **4t = 3048** and **11,431** weight levels. Every integer from 1 through 761 fails the strict inequality. In particular,

\[
82^{761}\le11416\cdot81^{761},\qquad
11431\cdot81^{762}<82^{762}.
\]

The threshold stage of [audit_fourtorsion.py](audit_fourtorsion.py) uses Python integers for every comparison and records its result in [FourTorsionChecks.json](FourTorsionChecks.json). For an additional mathematical minimality argument, set \(R(t)=(82/81)^t/(15t+1)\). Exact cross-multiplication gives

\[
R(t+1)>R(t)\quad\Longleftrightarrow\quad15t>1214.
\]

Thus \(R\) decreases from \(t=0\) through \(t=81\) and increases thereafter. Since \(R(0)=1\), the exact boundary checks at 761 and 762 suffice for minimality. The exhaustive search independently checks all smaller positive integers.

This is the minimal block count certified by this particular pigeonhole bound, not a claim that 3048 is the smallest possible counterexample dimension. The new theorem `FourTorsionRefinements.exceeds_three_pow_3048` proves this smaller example in Lean using the original `group_bound 762` and an exact `decide +kernel` inequality. It passed with warnings treated as errors and only the standard three axioms. No original source theorem was edited.

## Exact weight levels: a smaller arithmetic example

The same weighted alphabet has weight-count polynomial

\[
P(x)=1+2x+2x^2+4x^3+2x^4+4x^5+2x^6+4x^7+4x^8+4x^9+5x^{10}+8x^{11}+8x^{12}+8x^{13}+8x^{14}+16x^{15}.
\]

The coefficient of x^j in P(x)^t counts words of total weight j. The new Lean theorem `FourTorsionRefinements.group_weight_level` proves that every such weight level produces a proper-progression-free set in dimension 4t with exactly the same cardinality. Both refinement theorems are in [FourTorsionRefinements.lean](FourTorsionRefinements.lean), and their separate compiler check returned exit code 0 in approximately 3.5 seconds with only `propext`, `Classical.choice`, and `Quot.sound`.

Exact integer convolution finds the first positive t whose largest coefficient exceeds 81^t:

| t | Dimension 4t | Unique maximizing weight | Maximum coefficient / 81^t |
| ---: | ---: | ---: | ---: |
| 440 | 1760 | 4530 | 0.990097619919611828 |
| 441 | 1764 | 4541 | 1.001181911574161062 |

All coefficients at every t from 1 through 440 were tested and fail the strict comparison. At t=441, weight 4541 gives the strict inequality. The displayed ratios are decimal summaries; every deciding comparison uses exact Python integers. The script also checks the total coefficient mass 82^t and both endpoint coefficients at every step.

This gives an explicit arithmetic example in dimension **1764**, for this same construction. The exact generating-function coefficient calculation and its identification with the Lean word-count expression have **not** been formalized here. Consequently the fully Lean-checked smaller dimension is **3048**; dimension **1764** is supported by the independent exact arithmetic calculation and the mathematical weight-count identity. Neither number is asserted to be the globally smallest counterexample dimension.

Reproduce all finite checks with `python3 audit_fourtorsion.py --output FourTorsionChecks.json`. The script uses only the Python standard library, directly checks the alphabet's modular coordinate equations, exhaustively checks the two threshold ranges, and emits full exact integer witnesses. It does not download anything, call Lean, or replace the separate Lean replay. The JSON fields named `lean_compiled` describe these Python arithmetic checks; they do not describe the separate successful Lean replay of the dimension-3048 refinement.

## Bounded prior-literature search

The search used both available search engines, including stronger-coverage queries for the conjecture number, author names, “counterexample,” “refuted,” “disproved,” modulus four, the number 82, and the decimal 3.009216. Queries also searched arXiv for modulus-four lower bounds in 2024–2026 and inspected Elsholtz's publication list. The following primary sources provided useful context:

1. **Péter Pál Pach, “Bounds on the size of progression-free sets in Z_m^n” (2022).** An indexed [author PDF](https://cs.bme.hu/~ppp/publications/Bounds_on.pdf) repeats the growth-3 assertion as Conjecture 1. Direct retrieval of the PDF failed during this audit, so this is supporting search-index evidence only.

2. **Péter Pál Pach, “Algebraic Methods in Additive Combinatorics” (2025 doctoral dissertation).** The [primary PDF](https://real-d.mtak.hu/1768/7/pachpp_312_25_doktori_mu.pdf), PDF index 11, displays \(3^n/\sqrt n\ll r_3((\mathbb Z/4)^n)\le3.61\ldots^n\). This documents the bounds recorded in that dissertation; it is not a current completeness guarantee.

3. **Christian Elsholtz, Benjamin Klahn, and Gabriel F. Lipnik, “Large subsets of Z_m^n without arithmetic progressions” (2023).** The [primary full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC10073169/) discusses other progression lengths and records the earlier three-term lower bound. No refutation of the growth-3 conjecture was located there.

4. **Christian Elsholtz, Zach Hunter, Laura Proske, and Lisa Sauermann, “Improving Behrend's construction: Sets without arithmetic progressions in integers and over finite fields,” arXiv:2406.12290v1, 18 June 2024.** [Primary HTML](https://arxiv.org/html/2406.12290v1). Its Theorem 1.3 yields, for modulus four, exponential base \(4\sqrt{7/24}=\sqrt{14/3}\approx2.1602\), below 3. That general theorem therefore does not already give the asserted improvement at modulus four. The paper also uses distinct-term progressions.

The [author publication list](https://www.math.tugraz.at/~elsholtz/WWW/papers/papers.html) was another search route. It is not a complete citation index. No earlier disproof was located; no claim of novelty follows from this search.

## Review outcome and reporting limits

- **Clear:** primary-paper convention, finite extremal definition, weight-slicing argument, exact asymptotic implication, and base-7 interval transfer.
- **Independently checked:** the 82-point table's direct midpoint arithmetic and the displayed finite integer inequality.
- **Lean checked:** the complete reconstructed proof and all nine original axiom audits and both refinement audits.
- **Unresolved:** mathematical priority and exhaustive current literature status.

Credit remains with @Takkun-kohinata and the exact note parts. The alphabet is weighted, the finite-group convention is proper progressions, and the interval result is limited to the stated lower bound.

