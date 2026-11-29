# Independent review of the high-digit carry shortening

## Result

The candidate has a sound mathematical argument and preserves the exact target. I found no source or scope blocker. This is an independent static review; the coordinator owns the separate authorized Lean check.

- Target: `Erdos396.erdos_396.R1.H2.R2.H2.R1.H2.R1.H1`.
- Canonical path: `proofs/Erdos396.erdos_396.R1.H2.R2.H2.R1.H2.R1.H1.lean`.
- Reviewed candidate SHA-256: `b97890c80d285d4e6e2205f6f7b6dd3ca656c6778b9a0ac26d90bd72744090ff`.
- Main source Git blob: `b0bb848814078bb1be49224c8350f8a8e90623c7`.
- Parent Git blob: `4003e74545682daf804d1a3d59ca09ddc3ecdacc`.

## Mathematical argument

Fix an index `j` in the source filter. Membership in `Icc 1 (Nat.log p (2*n))` supplies `1 ≤ j`. Set

\[
A=p^{j-1},\qquad d=(n/A)\bmod p,\qquad R=n\bmod p^j.
\]

The local equality `he` establishes `A*p = p^j`, using the lower endpoint `1 ≤ j`. The pinned core identity

```lean
Nat.mod_mul_right_div_self (m n k : Nat) :
  m % (n * k) / n = m / n % k
```

and `Nat.div_mul_le_self` give `d*A ≤ R`. The source-filter hypothesis `p ≤ 2*d`, multiplied on the right by `A`, gives `p*A ≤ 2*d*A`. Therefore

\[
p^j=A p=p A\le 2dA\le 2R.
\]

These are precisely the equalities and inequalities available to the final `nlinarith`. The source-filter index remains in the same interval, so `Finset.card_le_card` proves the requested cardinality comparison.

Both reused core lemmas have no positivity assumptions. I read their full pinned declarations and proofs in Lean 4.33.1: `Init/Data/Nat/Mod.lean`, line 57, and `Init/Data/Nat/Div/Basic.lean`, line 302. Their zero cases are handled by the declarations themselves. Thus the anonymous prime and positive-`n` binders do not hide a missing hypothesis; those assumptions remain in the unchanged theorem type, while this pointwise implication happens to need less.

## Exact scope and substantive improvement

The candidate retains both imports from main and the exact `OMA.solution` type. Its interval, predicates, and both cardinalities come from the unchanged parent H1. It neither changes a definition nor introduces an additional assumption, axiom, placeholder, or target-theorem dependency. No forbidden proof construct was found.

The change replaces a full remainder decomposition by the quotient lower bound actually needed for the implication. Compared with the shortest pending argument, it also avoids constructing a separate universally quantified helper and rewriting the index as an existential successor. This is a substantive reuse of a proved arithmetic identity, with the same finite-set inclusion as the endpoint.

This theorem only says that a sufficiently high base-`p` digit implies a carry at that position, and hence bounds the corresponding count. It does not provide the simultaneous asymptotic witnesses required by the later Erdős396 hypotheses.

## Prior work, counts, and limits

The comment credits the original proof to [@DPS0340, PR #49570](https://github.com/lefttosolve2/open-math-agents/pull/49570) and the shorter pending proof to [@dogaozden, PR #57765](https://github.com/lefttosolve2/open-math-agents/pull/57765). The latter snapshot is at immutable head `5484d27000dae8ce41e98e6c4c7ba3a465b22574`, source blob `21afb92c764e23b7738104da64fba4b29e027442`. Both sources and the parent were read in full.

I independently checked that the coordinator's saved, complete 23-result search is covered by 23 changed-file lists and that only #57765 touches the exact canonical path. This audit reuses those saved primary records and does not claim a new remote search. The main snapshot is at `a4e49c2aa46cb090d7bd0b5ac583c7f327113386`.

Using the unchanged official `tools/prooflen.py` counting functions:

| Source | Significant characters |
|---|---:|
| Main | 1,465 |
| Shortest exact pending proof, #57765 | 564 |
| Reviewed candidate | 466 |

The candidate saves **98 characters, or 17.3759%**, against the shortest pending proof, satisfying both the 5% and 20-character requirements. It saves 999 characters against main. Hashes, exact type/import checks, count results, source coverage, and pinned lemma signatures are recorded in `Guards.json`.

No compiler, public action, or proof-source edit was performed by this reviewer. A successful local exact-H1 check and the full official canonical check remain separate validation evidence to be recorded by their owner.

## Completed check record reviewed

After the static review, I inspected the coordinator's successful `Check1Result.json` and `Check1.log`. I independently verified that `ExactTargetCheck.lean` contains the exact parent H1 and complete candidate theorem. The check exited 0 in 18.933844 seconds with only the three permitted axioms and no stderr. This adds exact-target local kernel evidence; the original ancestor import chain remains unbuilt locally. No additional compiler invocation was made for this audit.
