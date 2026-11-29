# Repeated-3967 H4: source-reuse audit

## Outcome

The exact target still asks for a uniform upper bound on a = v₂(n). This pass found no exact current proof or matching open descendant submission. It found that the most promising elementary numerical refinement is already proved in a neighboring merged reduction. No Lean invocation, new proof file, full-source note, or PR was made.

The lead posted PLAN #290847, then a precise source-map DEAD END #291212. The lease was released with reason missing_lemma at 2026-11-29 04:58:37.343 UTC, with HTTP 200 and {"ok":true}.

## Exact source and current-work check

The defining reduction is @DPS0340's merged [#46770](https://github.com/lefttosolve2/open-math-agents/pull/46770), head 2d310e590932112ee942ff6e82f0c40b26f115f6, merge 9e578797cb0d589a9aa9d5499af8eb5a694ef728. Its current source blob is17afd12900a9338c1dd358c12b457ad5234e1738. The exact proof path returned 404. The quoted open-title search returned 11 tokenized matches, incomplete_results=false; post-filtering by the full exact target/prefix left zero matches. These are bounded snapshot findings, not a global proof of absence.

All six returned notes and the guide/brief were read. In particular, @ipveka's notes 252165/252331 already supply the exponent restriction e3967 mod256≠128 and a finite-periodic-sieve escape lemma. This pass did not repeat them.

## Reusable cardinality-aware floors

The [merged neighboring R2.H1.R1 source](https://github.com/lefttosolve2/open-math-agents/blob/c6f75fd561e238adcb83141cae16e735caebfe7f/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H3.R1.H1.R2.H1.R1.lean) credits @ogawa-tdu and has blob 35cceafd0ef87c0661d046d7bfcba111d52ee0d6. The last commit touching that path in the inspected history was 414c4e3059fca924155d9146f7f0910b4590ba02.

Its private pair_weight_bound requires distinct x,y∈S, m≤card S, card S+3≤z for every z∈S, and the same rational product cap. The current H4 implies the size condition: card S≤4, and a member is either 3967 or at least 7756, so every member is at least card S+3. Substituting x=3967 gives the existing floors for every other member:

| Minimum cardinality | Existing member floor | Exact relaxed pair threshold |
| --- | ---: | --- |
| 2 | 7,756 | 13,875,316/1,789 |
| 3 | 15,292 | 24,970,853/1,633 |
| 4 | 50,003 | 250,014/5 |

Exact Fraction calculations independently recovered these constants; they are not new results and no fresh kernel check was performed. The lemmas are private, so normal import does not expose their names; any future source adaptation should retain attribution.

The neighboring restrictions theorem additionally assumes a mod3=2 member of S. That premise is not explicit in the present H4, so the whole theorem should not be transferred without supplying it. A separate unformalized mapping route is available: a>0 and 4∣a imply 2^a+1 is odd, is 2 mod3, and is not divisible by 5; it therefore has a prime divisor q≡2 mod3 other than 2 or 5. Component divisibility and the displayed mod3 rule then place q in S. This observation is not a new checked theorem or an independent missing premise. The direct pair-bound application does not require it.

## Related supplier result does not directly close H4

[PR #61252](https://github.com/lefttosolve2/open-math-agents/pull/61252) was open at head 92a31340c74c72f853da23bb8faf3621d48225c7. Its author reports an a≤20 proof for the repeated-8191-supplier H3 in the same broader 3967 family. No exact-head CI log was fetched in this audit.

The [defining supplier reduction](https://github.com/lefttosolve2/open-math-agents/blob/main/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H3.R1.H1.R1.H2.R2.H1.R1.lean), observed blob 741a13395f55bd5a6b081bc2d1143ca3c9e2188b, requires additional hypotheses: the broad-superset seed property; v7933=v8191=1; an explicit simple-supplier product statement; card S≥3; and an odd-exponent repeated prime supplying 8191 with the displayed residue condition. These are absent from the current H4. A proof of that H3 therefore cannot simply be applied here.

## Primary literature and remaining gap

The primary [Graham 1989 paper](https://www.mathstat.dal.ca/FQ/Scanned/27-4/graham.pdf), page 317, explicitly assumes squarefree odd part and classifies the three corresponding unitary-perfect numbers. The present H4 explicitly assumes a nonsquarefree odd part, with 3967 repeated. The brief's generic claim that this exact uniform target is already established in the literature is unsupported by that reference. The [Erdős1052 primary catalog](https://www.erdosproblems.com/1052) still describes the general finiteness question as open in the retrieved page. The forum URL was restricted in this environment; that limitation is not a claim about its contents.

The actual unresolved target requires a uniform bound on a through component coupling or another global argument. Existing numerical floors and finite fixed-prime periodic exclusions do not furnish that bound by themselves.
