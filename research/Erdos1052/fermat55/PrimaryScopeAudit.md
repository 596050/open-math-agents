# Independent source and scope audit: the F55 exclusion

## Mathematical scope

The completed `Fermat55Application.lean` was read independently. Its final theorem assumes actual `Erdos1052.IsUnitaryPerfect n`, the exact H4 equivalence

```lean
∀ p, p.Prime ∧ p ≠ 2 ∧ p ^ 2 ∣ n ↔ p = z
```

and `7 ≤ z`, `z < 2100`. It concludes

```lean
padicValNat 2 n % 2 ^ 56 ≠ 2 ^ 55
```

This scope is sound. A contrary residue makes the exponent an odd multiple of `2^55`, so Robinson's prime `P = 4179340454199820289` divides the unitary 2-component and hence divides `n`. Because `z < 2100 < P`, the unique-repeated-prime hypothesis makes P simple. Therefore `P + 1` divides the unitary-divisor product `2*n`. The certificate `9 ∣ P+1` gives `9 ∣ n`, which forces `z = 3`, contradicting `7 ≤ z`.

The generic helper `exceptional_eq_three_of_large_successor` correctly assumes only the forward unique-repeat implication, `P.Prime`, `P ∣ n`, `z < P`, and `9 ∣ P+1`, in addition to unitary perfection. It derives `P ≠ 2` from the last premise. No exponent-of-z assumption is used. The conclusion must not be generalized to arbitrary z without excluding `z = 3` and ensuring `P ≠ z`.

No uniform bound on `padicValNat 2 n` follows from this exclusion alone. No new proof of H4 is claimed. This independent audit did not rerun Lean; the preparation agent reports successful pinned-kernel checks with warnings treated as errors and only the allowed axioms.

## Primary historical record

The original Robinson paper was visually inspected in the [OEIS-hosted scan](https://oeis.org/A002253/a002253_1.pdf). Table 2 on journal page 679 records the row `k = 29`, `n = 57`, `m = 55`, date 1956, discoverer Robinson (SWAC), in the table of factors `k*2^n+1` of Fermat numbers F_m.

This is Raphael M. Robinson, *A report on primes of the form k·2^n+1 and on factors of Fermat numbers*, Proceedings of the American Mathematical Society 9 (1958), 673–681, [DOI 10.1090/S0002-9939-1958-0096614-7](https://doi.org/10.1090/S0002-9939-1958-0096614-7). The [separate scan](https://oeis.org/A002253/a002253.pdf) begins with the article's first page; the remainder contains other material. The 1957 preliminary paper was not independently inspected in this audit.

The [FermatSearch factor table](https://www.fermatsearch.org/factors/faclist.php) and [Keller's table](https://homes.cerias.purdue.edu/~ssw/keller.html) agree on `(55, 29, 57)` and the 1956 attribution. The factor and its discovery are prior work.

## Existing formal divisor certificates

Focused GitHub code search for the full decimal P found two source files at indexed repository commit `fdcc35d56673652e8b1f71961aabf18dbfc89465`:

- [Fermat composite proof](https://github.com/lefttosolve2/open-math-agents/blob/fdcc35d56673652e8b1f71961aabf18dbfc89465/proofs/Fermat.fermat_number_are_composite.R1.H2.R1.H1.lean): `OMA.FermatComposite2.sq_spec`, `comp`, and `listed`, including `comp 55 4179340454199820289 (by decide +kernel)`.
- [OEIS Fermat-tail reduction](https://github.com/lefttosolve2/open-math-agents/blob/fdcc35d56673652e8b1f71961aabf18dbfc89465/reductions/OeisA78680.conjecture.R1.H1.R1.H2.R1.lean): the public `divisor_iff` equates divisibility by F_n with n modular squarings; `table_composite` includes `(55, 4179340454199820289)`.

These sources already provide formal divisibility/compositeness evidence. They do not prove primality of P or state this actual-unitary-perfect H4 exclusion. The new packet should be credited as an H4 application with an independently checked Lucas primality certificate, not a new factor discovery or the first formal divisibility certificate.

## H4 reduction slots and pending overlap

The exact parent is `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H4`.

| Slot | Verified status | Mathematical scope |
|---|---|---|
| R1, [#12517](https://github.com/lefttosolve2/open-math-agents/pull/12517) | Merged; commit `a83f74ece66b60f2518c019a0cd4419e2ba2e4b2` | Splits the exponent of z modulo 8, with finite surviving z lists. |
| R2, [#13718](https://github.com/lefttosolve2/open-math-agents/pull/13718) | Merged; commit `11c164cfee9c492de27ed2c53e3934aa7907bdf8` | Proves a ≤ 9 for 265 of 314 possible z; leaves z = 257, 43 heavier primes, and {7,11,17,19,31}. |
| R3, [#39083](https://github.com/lefttosolve2/open-math-agents/pull/39083) | Open at `3a0d3c6359ceb1d42e2f190d36d381c21f51328d`; [successful check](https://github.com/lefttosolve2/open-math-agents/actions/runs/46179312344) | Splits odd a, 5-present, and 5-absent Fermat-witness branches. Its `sources` lemma already excludes `9 ∣ p+1` for a simple odd prime p. It does not specialize the F55 factor. |

Thus there is no unoccupied direct H4 reduction slot. An arbitrary small-z/large-z split would also overlap existing work: [#41060](https://github.com/lefttosolve2/open-math-agents/pull/41060) already proposes the R2.H2 split at z = 127. No new independent reduction is recommended from the two excluded classes alone.

One stronger pending result overlaps part of the application: [#39846](https://github.com/lefttosolve2/open-math-agents/pull/39846), head `6edf2fd9a8570c28fe25463af0928696b4ce8905`, has [successful check 46181521093](https://github.com/lefttosolve2/open-math-agents/actions/runs/46181521093). It excludes every `4 ∣ a` case for the 43-prime R2.H2 subset, so it already covers class 55 on that subset. Its scope does not cover all H4, in particular the five exceptional z values in R2.H3.

The recent descendant sources #41514, #41281, #40871, #39846, and #41060 were inspected for an explicit F55/P specialization; none contains one. Focused PR searches for `F55` and the full P constant returned no results. H4 notes were read through #198407 and the subsequent board update through #199330, which contains our reservation. This was a bounded prior-work check, not an exhaustive search of every public branch or unnamed equivalent theorem.

## Recommendation

Publish the checked actual-H4 class-55 exclusion and its reusable helper as the planned scoped research handoff, with the preceding historical and formal credits. Do not open a duplicate direct reduction, describe the general successor-square mechanism as new, or claim that H4's uniform-bound target is solved.
