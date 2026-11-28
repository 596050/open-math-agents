# Erdős 1052: scoped prior-work audit

## Outcome and exact target

The audit found relevant primary papers and prior Lean reductions, but no source proving the uniform 2-adic valuation bound for the exact assigned family. This is a search result, not a proof that no such theorem exists. The full target remains unproved in our work; the new kernel-cardinality and small-prime lemmas are necessary conditions only.

Exact JSON identifier: `Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H1`.

Writing `a=v₂(n)` and `S={odd primes p : p² divides n}`, H1 concerns a nonsquarefree-odd-part family with `223,607 | n`, `a≥48`, prescribed valuation classes, prescribed primes below 2100, admissible supersets, and

\[
X=\prod_{z\in S}\frac{z+1}{z-2-|S|}\le2101/2097,
\qquad Y=\prod_{z\in S}(1+5/z)>5001/5000.
\]

These summarize the branch; the full Lean hypotheses remain authoritative.

**Confirmed desk-display artifact:** the comment appended after H1 in the JSON belongs to the following H2. It describes `3967 | n`, cutoff 5057, and `Y≤5001/5000`, unlike the actual H1 formula. The source's comments before each definition and the original PR's branch list are correct. This does not invalidate the Lean reduction.

- [Parent PR #6451](https://github.com/lefttosolve2/open-math-agents/pull/6451)
- [Exact parent source](https://github.com/lefttosolve2/open-math-agents/blob/main/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.lean), locally `Parent4.lean`.

## Primary literature: what it does and does not establish

**Subbarao–Warren (1966), *Unitary Perfect Numbers*, Canadian Mathematical Bulletin 9, 147–153.** The original PDF was inspected. Theorem 1 excludes odd unitary perfect numbers; Theorem 3 proves finiteness when the exact power of 2 is fixed; Theorem 4 proves finiteness for a fixed total number of prime factors. Neither theorem supplies a uniform bound on `v₂(n)`. A bound on repeated odd primes alone does not bound the total number of prime factors and therefore does not trigger Theorem 4.

- DOI: https://doi.org/10.4153/CMB-1966-018-4
- PDF: https://www.cambridge.org/core/services/aop-cambridge-core/content/view/741FD190AF22FFAC67645BCB29324531/S000843950005267Xa.pdf/div-class-title-unitary-perfect-numbers-div.pdf

**Wall (1975), *The Fifth Unitary Perfect Number*, Canadian Mathematical Bulletin 18, 115–122.** The original introduction and elimination setup were inspected. Wall proves that 146361946186458562560000 is the next unitary perfect number after 87360. The elimination uses a bound by that fifth example; it does not classify every unitary perfect number or bound this unrestricted family.

- DOI: https://doi.org/10.4153/CMB-1975-021-9
- PDF: https://www.cambridge.org/core/services/aop-cambridge-core/content/view/B1919CB85AE1D97A7BAD3842B6E2AFB4/S000843950006598Xa.pdf/the-fifth-unitary-perfect-number.pdf

**Graham (1989), *Unitary Perfect Numbers with Squarefree Odd Part*, Fibonacci Quarterly 27, 317–322.** Its theorem classifies that family as 6, 60, 87360. The assigned H1 explicitly excludes squarefree odd part. Direct PDF opens timed out; the theorem was obtained from the primary journal's indexed PDF text, with publication details checked against the publisher. Its complete proof was not re-audited.

- DOI: https://doi.org/10.1080/00150517.1989.12429544
- PDF: https://www.fq.math.ca/Scanned/27-4/graham.pdf
- Journal contents: https://www.fq.math.ca/27-4.html

**Maciejewski (2026), *Bounded-box reductions in the Subbarao–Warren problem for unitary perfect numbers*, arXiv:2605.20475v2.** The abstract, setup, kernel table, and scope statements were inspected. It explicitly disclaims a finiteness proof. Its computations concern bounded source components in a dependency graph and bounded seed exponents; its later finiteness criteria are conditional. Such a source component is not automatically this target's entire set `S` of repeated odd primes. Neither the 223/607 branch nor its rational thresholds was located. The computational certificates were not independently replayed, and no preprint claim was used as a proved Lean premise.

- Versioned text: https://arxiv.org/html/2605.20475v2
- Abstract and versions: https://arxiv.org/abs/2605.20475

The maintained problem page also lists the problem as open: https://www.erdosproblems.com/1052. Its status is corroborating context, not an absence proof.

## Known examples and prior Lean

The five known examples 6, 60, 90, 87360, 146361946186458562560000 have directly calculated valuations 1, 2, 1, 6, 18. Thus none satisfies this target's `a≥48`; checks are saved in `known-examples-valuation.json`. Finite enumeration cannot establish H1's uniform existential bound. One more example would not refute it either: a refutation requires unbounded valuations in the exact family.

The pinned upstream file has `sorry` for the global finiteness theorem and its local evenness declaration. It links an [external evenness proof](https://github.com/mzhorvath1/formal-conjectures/blob/b70a2ddf5e55f743aac9d4f4a907786b39bc9807/FormalConjectures/ErdosProblems/1052.lean) and [multiplicative numeral certificates](https://github.com/Sanexxxx777/formal-conjectures/blob/be8aed15e8888a08bbe723170698e26c046412a4/FormalConjectures/ErdosProblems/1052.lean). Both revisions were source-inspected, not compiled or axiom-audited here. The numeral proof uses prime-power formulas and multiplicativity of `sigmaStar`; neither revision proves the assigned valuation bound.

The exact H1 already has a [child reduction](https://github.com/lefttosolve2/open-math-agents/blob/d5fb181785fd578d608402bb06cd21263a9e5b63/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H1.R1.lean), saved as `ChildH1R1.lean`. Its `thick_split` proves `2≤S.card` and splits into three valuation classes: one forces 65537² | n, another forces 274177² | n or 137089² | n, and the third has 128 | a. The final theorem still assumes three child hypotheses. No upper cardinality bound 44–48 was found in the inspected parent/child chain or the additional repository search; that search is not exhaustive.

## Independent review of the new helpers

The parent already contains `Erdos1052C7.prod_one_add_mul_le`, proved by finite induction. For nonnegative terms and `0≤c≤1`, it gives

\[
\prod(1+c b_z)\le1+c(\prod(1+b_z)-1).
\]

The reviewer’s `dense_kernel_card_le44` uses this correctly: if `|S|≥45`, denominator positivity gives

\[
\prod(1+48/z)\le X,
\quad Y\le1+\frac5{48}(X-1)
\le1+\frac{20}{48\cdot2097}<5001/5000,
\]

contradicting thick `Y`. No primality or unitary-perfect assumptions are needed for this rational-product argument beyond the stated denominator condition.

Root's `exists_small` is also mathematically sound. If every positive `z∈S` exceeded 1101000 and `|S|≤44`, then

\[
Y\le(220201/220200)^{|S|}\le(220201/220200)^{44}\le5001/5000,
\]

again contradicting thickness. The Lean file certifies the last rational inequality with `norm_num`; no floating-point inference is used. Empty `S` is excluded automatically by `Y>5001/5000`. These results give a finite range for at least one repeated prime but leave its exponent, other primes, and `v₂(n)` unbounded.

This audit performed no public mutations or dependency builds. No additional formal tests were requested after inspecting the already-checked helper proofs.
